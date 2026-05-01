"""IL export preflight — invariant checks run before generate_il emission.

Partial IL export hides data corruption behind artifacts that look parseable,
so emission aborts (via 422 at the caller) if any invariant fails. Diagnostics
are returned structured so the caller can surface them to UIs or logs without
re-parsing free-text.

Invariants:

1. ``entry_point`` resolves to exactly one object. Qualified form
   (``scope.object``) must match; bare form (``object``) must resolve to a
   single object across all scopes.
2. Every ``ObjectField``/``SwitchAction`` with a complex type
   (enum/bitfield/object/switch) references an entity that exists in the
   parser, in the declared scope if specified.
3. Every ``ObjectField``/``SwitchAction`` whose ``type`` is not a built-in is
   declared in ``configuration.user_types``.
4. Cardinality: a single ``ObjectField`` carries at most one
   ``conditional_field`` and at most one ``until_conditional``. The emitter
   currently silently takes ``[0]`` on these collections — preflight catches
   the latent corruption here rather than letting the emitter drop data.
5. Standalone enum fields/actions must not reference sub-byte enums. Narrow
   enums belong inside bitfields; the current codegen/runtime path does not
   support a bare ``enum`` field/action with size < 8 bits.
6. Enum values must be unsigned integers within the enum's bit width, and no
   two values in the same enum may share the same number.
7. Bitfield fields must stay inside the parent bitfield's bit width, and
   fields in the same bitfield must not overlap.
8. Object field offsets must not have gaps when ordered by offset. This is
   enforced at preflight/export time (not during authoring) so users can build
   incrementally.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from models import COMPLEX_TYPES, VALID_FIELD_TYPES
from validators import coerce_enum_value_number, enum_max_value_for_size


# Complex-type keywords the emitter routes through. ``bits`` is the IL output form of a bitfield reference.
_REFERENCE_TYPE_SET_BY_KEYWORD = {
    "enum": "enums",
    "bitfield": "bitfields",
    "object": "objects",
    "switch": "switches",
}


def run_preflight(parser) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Validate the parser's DB state for IL emission.

    Returns:
        (diagnostics, resolved_entry_point)
        diagnostics: empty on success, list of structured violations otherwise.
        resolved_entry_point: qualified ``scope.object`` string on success, else None.
    """
    config = parser.configuration
    if config is None:
        return [{"kind": "missing_configuration", "reason": "Parser has no configuration"}], None

    scope_name_by_id = {scope.id: scope.name for scope in config.scopes}

    # Indices of entities available in this parser, keyed by (scope_name, entity_name)
    indices: Dict[str, set] = {
        "enum":     {(scope_name_by_id.get(e.scope_id), e.name) for e in parser.enums},
        "bitfield": {(scope_name_by_id.get(b.scope_id), b.bitfield_name) for b in parser.bitfields},
        "object":   {(scope_name_by_id.get(o.scope_id), o.name) for o in parser.objects},
        "switch":   {(scope_name_by_id.get(s.scope_id), s.name) for s in parser.switches},
    }
    enum_sizes_by_name = {e.name: e.size for e in parser.enums}

    user_type_names = {ut.type_name for ut in config.user_types if ut.type_name}

    diagnostics: List[Dict[str, Any]] = []

    # ---- 1. entry_point resolution ----
    resolved_entry_point = _check_entry_point(config, parser, diagnostics)

    # ---- 6 + 7. enum value and bitfield layout checks ----
    _check_enum_values(parser, diagnostics)
    _check_bitfields(parser, diagnostics)

    # ---- 2 + 3 + 4. field / action / cardinality checks ----
    for obj in parser.objects:
        scope_name = scope_name_by_id.get(obj.scope_id)
        _check_object_field_offsets(obj, diagnostics)
        for field in obj.fields:
            _check_object_field(
                obj, field, scope_name, indices, enum_sizes_by_name, user_type_names, diagnostics,
            )

    for switch in parser.switches:
        switch_scope = scope_name_by_id.get(switch.scope_id)
        actions: List[Any] = []
        for option in switch.options:
            if option.action is not None:
                actions.append(option.action)
        if switch.default_action is not None:
            actions.append(switch.default_action)
        for action in actions:
            _check_switch_action(
                switch,
                action,
                switch_scope,
                indices,
                enum_sizes_by_name,
                user_type_names,
                diagnostics,
            )

    return diagnostics, resolved_entry_point


def _check_enum_values(parser, diagnostics: List[Dict[str, Any]]) -> None:
    for enum in parser.enums:
        max_value = enum_max_value_for_size(enum.size)
        seen: Dict[int, Any] = {}
        for value in enum.values:
            number = coerce_enum_value_number(value.field_value)
            if number is None:
                diagnostics.append({
                    "kind": "enum_value_not_integer",
                    "enum": enum.name,
                    "enum_value_id": value.id,
                    "enum_value_name": value.field_name,
                    "raw_value": value.field_value,
                    "reason": (
                        f"enum value '{value.field_name}' in enum '{enum.name}' "
                        "must be an integer"
                    ),
                })
                continue
            if number < 0 or number > max_value:
                diagnostics.append({
                    "kind": "enum_value_out_of_range",
                    "enum": enum.name,
                    "enum_size": enum.size,
                    "enum_value_id": value.id,
                    "enum_value_name": value.field_name,
                    "enum_value": number,
                    "max_value": max_value,
                    "reason": (
                        f"enum value '{value.field_name}' has value {number}; "
                        f"enum '{enum.name}' is {enum.size} bits wide and "
                        f"allows 0 through {max_value}"
                    ),
                })
                continue

            previous = seen.get(number)
            if previous is not None and previous.id != value.id:
                diagnostics.append({
                    "kind": "enum_value_duplicate",
                    "enum": enum.name,
                    "enum_value": number,
                    "enum_value_ids": [previous.id, value.id],
                    "enum_value_names": [previous.field_name, value.field_name],
                    "reason": (
                        f"enum '{enum.name}' has multiple values with number "
                        f"{number}: '{previous.field_name}' and "
                        f"'{value.field_name}'"
                    ),
                })
            else:
                seen[number] = value


def _check_bitfields(parser, diagnostics: List[Dict[str, Any]]) -> None:
    for bitfield in parser.bitfields:
        max_bit = bitfield.bitfield_size - 1
        intervals: List[Tuple[int, int, Any]] = []

        for field in bitfield.fields:
            start = field.starting_bit
            end = field.ending_bit if field.ending_bit is not None else start
            if start is None or end is None:
                diagnostics.append({
                    "kind": "bitfield_field_missing_bits",
                    "bitfield": bitfield.bitfield_name,
                    "field": field.field_name,
                    "reason": "bitfield fields must define starting_bit and ending_bit",
                })
                continue
            if start < 0 or end < 0 or start > end or end > max_bit:
                diagnostics.append({
                    "kind": "bitfield_field_out_of_range",
                    "bitfield": bitfield.bitfield_name,
                    "bitfield_size": bitfield.bitfield_size,
                    "field": field.field_name,
                    "starting_bit": start,
                    "ending_bit": end,
                    "reason": (
                        f"bitfield field '{field.field_name}' uses bits "
                        f"{_format_bit_range(start, end)}; bitfield "
                        f"'{bitfield.bitfield_name}' is {bitfield.bitfield_size} "
                        f"bits wide and allows indexes 0 through {max_bit}"
                    ),
                })
                continue

            intervals.append((start, end, field))

        intervals.sort(key=lambda item: (item[0], item[1], item[2].id))
        for index in range(1, len(intervals)):
            prev_start, prev_end, previous = intervals[index - 1]
            start, end, current = intervals[index]
            if start <= prev_end:
                overlap_start = max(prev_start, start)
                overlap_end = min(prev_end, end)
                diagnostics.append({
                    "kind": "bitfield_field_overlap",
                    "bitfield": bitfield.bitfield_name,
                    "fields": [previous.field_name, current.field_name],
                    "field_ids": [previous.id, current.id],
                    "overlap": _format_bit_range(overlap_start, overlap_end),
                    "reason": (
                        f"bitfield '{bitfield.bitfield_name}' has overlapping "
                        f"fields '{previous.field_name}' and "
                        f"'{current.field_name}' on bit range "
                        f"{_format_bit_range(overlap_start, overlap_end)}"
                    ),
                })


def _check_object_field_offsets(obj, diagnostics: List[Dict[str, Any]]) -> None:
    if len(obj.fields) < 2:
        return

    offsets = sorted(
        (field.offset, field.id, field.name)
        for field in obj.fields
        if field.offset is not None
    )
    if len(offsets) < 2:
        return

    for index in range(1, len(offsets)):
        prev_offset, prev_id, prev_name = offsets[index - 1]
        curr_offset, curr_id, curr_name = offsets[index]
        expected = prev_offset + 1
        if curr_offset == prev_offset:
            diagnostics.append({
                "kind": "object_field_offset_duplicate",
                "object": obj.name,
                "field_ids": [prev_id, curr_id],
                "fields": [prev_name, curr_name],
                "offset": curr_offset,
                "reason": (
                    f"object '{obj.name}' has duplicate field offsets at {curr_offset} "
                    f"for '{prev_name}' and '{curr_name}'"
                ),
            })
            continue
        if curr_offset > expected:
            diagnostics.append({
                "kind": "object_field_offset_gap",
                "object": obj.name,
                "previous_field_id": prev_id,
                "previous_field": prev_name,
                "previous_offset": prev_offset,
                "next_field_id": curr_id,
                "next_field": curr_name,
                "next_offset": curr_offset,
                "missing_offsets": list(range(expected, curr_offset)),
                "reason": (
                    f"object '{obj.name}' has a gap between offsets {prev_offset} and "
                    f"{curr_offset}; missing {expected} through {curr_offset - 1}"
                ),
            })

def _format_bit_range(start: int, end: int) -> str:
    if start == end:
        return str(start)
    return f"{start}-{end}"


def _check_entry_point(config, parser, diagnostics: List[Dict[str, Any]]) -> Optional[str]:
    raw = (config.entry_point or "").strip()
    if not raw:
        diagnostics.append({
            "kind": "entry_point_missing",
            "reason": "entry_point is required for IL export",
        })
        return None

    scope_name_by_id = {scope.id: scope.name for scope in config.scopes}
    # Collect objects by bare name across scopes
    by_name: Dict[str, List[Tuple[str, Any]]] = defaultdict(list)
    scope_name_of: Dict[int, str] = {}
    for obj in parser.objects:
        scope_name_of[obj.id] = scope_name_by_id.get(obj.scope_id)
        by_name[obj.name].append((scope_name_by_id.get(obj.scope_id), obj))

    resolved_obj = None
    resolved_qualified = None

    if "." in raw:
        scope_part, _, object_part = raw.partition(".")
        matches = [
            obj for obj in parser.objects
            if scope_name_by_id.get(obj.scope_id) == scope_part and obj.name == object_part
        ]
        if not matches:
            diagnostics.append({
                "kind": "entry_point_not_found",
                "entry_point": raw,
                "reason": f"no object '{object_part}' exists in scope '{scope_part}'",
            })
            return None
        resolved_obj = matches[0]
        resolved_qualified = raw
    else:
        # Bare form: resolve uniquely
        candidates = by_name.get(raw, [])
        if not candidates:
            diagnostics.append({
                "kind": "entry_point_not_found",
                "entry_point": raw,
                "reason": f"no object named '{raw}' exists in any scope",
            })
            return None
        if len(candidates) > 1:
            diagnostics.append({
                "kind": "entry_point_ambiguous",
                "entry_point": raw,
                "candidate_scopes": sorted([s for s, _ in candidates if s]),
                "reason": (
                    f"'{raw}' matches {len(candidates)} objects across scopes; "
                    "qualify as 'scope.object'"
                ),
            })
            return None
        scope, resolved_obj = candidates[0]
        resolved_qualified = f"{scope}.{raw}"

    # Entry point must be unparameterized — the compiler's top-level wrapper can't supply dependency inputs.
    if resolved_obj is not None and len(resolved_obj.depends_on) > 0:
        dep_names = [dep.name for dep in resolved_obj.depends_on]
        diagnostics.append({
            "kind": "entry_point_parameterized",
            "entry_point": resolved_qualified,
            "object": resolved_obj.name,
            "dependencies": dep_names,
            "reason": (
                f"entry_point object '{resolved_obj.name}' has "
                f"{len(dep_names)} dependencies ({', '.join(dep_names)}) — "
                "entry points must be unparameterized envelopes because "
                "the packet boundary cannot supply dependency inputs"
            ),
        })
        return None

    return resolved_qualified


def _check_object_field(obj, field, scope_name, indices, enum_sizes_by_name, user_type_names, diagnostics):
    ftype = field.type

    # Cardinality (emitter silently picks [0] otherwise)
    if len(field.conditional_fields) > 1:
        diagnostics.append({
            "kind": "field_multiple_conditionals",
            "object": obj.name,
            "field": field.name,
            "count": len(field.conditional_fields),
            "reason": "emitter supports at most one conditional per field",
        })
    if len(field.until_conditionals) > 1:
        diagnostics.append({
            "kind": "field_multiple_untils",
            "object": obj.name,
            "field": field.name,
            "count": len(field.until_conditionals),
            "reason": "emitter supports at most one until per field",
        })

    # Type must be built-in or declared user type
    if ftype and ftype not in VALID_FIELD_TYPES and ftype not in user_type_names:
        diagnostics.append({
            "kind": "field_undeclared_type",
            "object": obj.name,
            "field": field.name,
            "type": ftype,
            "reason": (
                "type is neither a built-in nor a declared custom type; "
                "declare it in configuration CustomFieldTypes"
            ),
        })

    # Complex reference existence
    if ftype in _REFERENCE_TYPE_SET_BY_KEYWORD:
        _check_reference_exists(
            kind=ftype,
            ref_name=field.reference_type,
            ref_scope=field.reference_scope,
            indices=indices,
            diagnostics=diagnostics,
            owner_kind="object_field",
            owner_context={"object": obj.name, "field": field.name},
        )
        if ftype == "enum":
            _check_sub_byte_enum_usage(
                owner_kind="object_field",
                owner_context={"object": obj.name, "field": field.name},
                ref_name=field.reference_type,
                enum_sizes_by_name=enum_sizes_by_name,
                diagnostics=diagnostics,
            )

    # list element type: if it's a complex-type keyword, reference_type must resolve
    if ftype == "list" and field.element_type in _REFERENCE_TYPE_SET_BY_KEYWORD:
        _check_reference_exists(
            kind=field.element_type,
            ref_name=field.reference_type,
            ref_scope=field.reference_scope,
            indices=indices,
            diagnostics=diagnostics,
            owner_kind="object_field",
            owner_context={"object": obj.name, "field": field.name, "element_type": field.element_type},
        )


def _check_switch_action(switch, action, switch_scope, indices, enum_sizes_by_name, user_type_names, diagnostics):
    atype = action.action_type

    # Type validity (built-in or declared custom)
    if atype and atype not in VALID_FIELD_TYPES and atype not in user_type_names:
        diagnostics.append({
            "kind": "switch_action_undeclared_type",
            "switch": switch.name,
            "action": action.action_name,
            "type": atype,
            "reason": (
                "type is neither a built-in nor a declared custom type; "
                "declare it in configuration CustomFieldTypes"
            ),
        })

    # Complex references on the action itself
    if atype in _REFERENCE_TYPE_SET_BY_KEYWORD:
        _check_reference_exists(
            kind=atype,
            ref_name=action.reference_type,
            ref_scope=action.scope,
            indices=indices,
            diagnostics=diagnostics,
            owner_kind="switch_action",
            owner_context={"switch": switch.name, "action": action.action_name},
        )
        if atype == "enum":
            _check_sub_byte_enum_usage(
                owner_kind="switch_action",
                owner_context={"switch": switch.name, "action": action.action_name},
                ref_name=action.reference_type,
                enum_sizes_by_name=enum_sizes_by_name,
                diagnostics=diagnostics,
            )

    # list action: element_type may be a complex keyword referencing another entity
    if atype == "list" and action.element_type in _REFERENCE_TYPE_SET_BY_KEYWORD:
        _check_reference_exists(
            kind=action.element_type,
            ref_name=action.reference_type,
            ref_scope=action.scope,
            indices=indices,
            diagnostics=diagnostics,
            owner_kind="switch_action",
            owner_context={
                "switch": switch.name,
                "action": action.action_name,
                "element_type": action.element_type,
            },
        )


def _check_reference_exists(
    kind: str,
    ref_name: Optional[str],
    ref_scope: Optional[str],
    indices: Dict[str, set],
    diagnostics: List[Dict[str, Any]],
    owner_kind: str,
    owner_context: Dict[str, Any],
) -> None:
    if not ref_name:
        diagnostics.append({
            "kind": f"{owner_kind}_missing_reference",
            "referenced_kind": kind,
            **owner_context,
            "reason": f"{kind}-typed {owner_kind} has no reference_type set",
        })
        return

    index = indices.get(kind, set())
    if ref_scope:
        if (ref_scope, ref_name) not in index:
            diagnostics.append({
                "kind": f"{owner_kind}_reference_not_found",
                "referenced_kind": kind,
                "reference_type": ref_name,
                "reference_scope": ref_scope,
                **owner_context,
                "reason": (
                    f"no {kind} named '{ref_name}' exists in scope '{ref_scope}'"
                ),
            })
        return

    # Scope unspecified: accept any match across scopes
    if not any(name == ref_name for _scope, name in index):
        diagnostics.append({
            "kind": f"{owner_kind}_reference_not_found",
            "referenced_kind": kind,
            "reference_type": ref_name,
            **owner_context,
            "reason": f"no {kind} named '{ref_name}' exists in any scope",
        })


def _check_sub_byte_enum_usage(
    *,
    owner_kind: str,
    owner_context: Dict[str, Any],
    ref_name: Optional[str],
    enum_sizes_by_name: Dict[str, Optional[int]],
    diagnostics: List[Dict[str, Any]],
) -> None:
    if not ref_name:
        return

    enum_size = enum_sizes_by_name.get(ref_name)
    if enum_size is None or enum_size >= 8:
        return

    diagnostics.append({
        "kind": f"{owner_kind}_sub_byte_enum_requires_bitfield",
        **owner_context,
        "enum": ref_name,
        "enum_size": enum_size,
        "reason": (
            f"enum '{ref_name}' is {enum_size} bits wide; standalone enum "
            "fields/actions narrower than 8 bits must be modeled inside a bitfield"
        ),
    })
