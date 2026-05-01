"""IL import — materialize a PIL bundle into a full parser row tree.

Mirror of ``generate_intermediate_language`` in ``blueprints/parsers.py``. The
materializer runs inside a single SQLAlchemy transaction; the caller commits
on success and rolls back on any exception (including preflight failure).

Bundle shape (same as the export format):

    {
      "general": {
        "config.json":    {...},
        "enums.json":     [...],
        "bitfields.json": [...],
        "objects.json":   [...],
        "switches.json":  [...],
      },
      "common_commands":     {"enums.json": [...], ...},
      "universal_commands":  {"enums.json": [...], ...},
      ...
    }

Only ``general/config.json`` is required. Per-entity files are optional and
default to ``[]`` when absent. ``referenceCount`` is ignored (computed on
export, not stored).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from models import (
    Bitfield,
    BitfieldField,
    ConditionalField,
    ConditionalTuple,
    Configuration,
    Dependency,
    Enum,
    EnumValue,
    Input,
    Object,
    ObjectField,
    Parser,
    PortTuple,
    Scope,
    Switch,
    SwitchAction,
    SwitchOption,
    UntilConditional,
    UserType,
    db,
)
from validators import MAX_ENUM_VALUE, coerce_enum_value_number


class ImportError(Exception):
    """Raised with a user-facing message + HTTP status when materialization fails."""

    def __init__(self, message: str, status: int = 400, details: Any = None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.details = details


_OBJECT_FIELD_TYPE_MAP = {"bits": "bitfield"}
_COMPLEX_TYPES = {"enum", "object", "bitfield", "switch"}


def _map_field_type(raw_type: Optional[str]) -> Optional[str]:
    if raw_type is None:
        return None
    return _OBJECT_FIELD_TYPE_MAP.get(raw_type, raw_type)


def _parse_bits(bits_str: Any) -> Tuple[int, int]:
    """Parse '4..7' -> (4, 7). Single-bit '3' -> (3, 3)."""
    if isinstance(bits_str, int):
        return bits_str, bits_str
    text = str(bits_str or "0")
    if ".." in text:
        lo, hi = text.split("..", 1)
        return int(lo), int(hi)
    val = int(text)
    return val, val


def _unique_parser_name(base: str) -> str:
    """Pick the next available ``{base} (N)`` suffix for rename-on-conflict."""
    if not Parser.query.filter_by(parser_name=base).first():
        return base
    idx = 2
    while True:
        candidate = f"{base} ({idx})"
        if not Parser.query.filter_by(parser_name=candidate).first():
            return candidate
        idx += 1


def _resolve_on_conflict(parser_name: str, on_conflict: str) -> str:
    """Apply the conflict strategy. May delete a parser for ``replace``.

    Returns the (possibly adjusted) parser_name to use.
    """
    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if not existing:
        return parser_name

    if on_conflict == "rename":
        return _unique_parser_name(parser_name)

    if on_conflict == "replace":
        db.session.delete(existing)
        db.session.flush()
        return parser_name

    raise ImportError(
        f"parser name '{parser_name}' already exists",
        status=409,
        details={"existing_parser_id": existing.id, "parser_name": parser_name},
    )


def _materialize_config(
    config_dict: Dict[str, Any],
    scope_names: List[str],
) -> Configuration:
    port_tuple_rows = []
    for port in config_dict.get("Ports", []) or []:
        if "protocol" not in port or "port" not in port:
            raise ImportError("port tuple missing protocol/port")
        port_tuple_rows.append(
            PortTuple(protocol=port["protocol"], port=port["port"])
        )

    config = Configuration(
        entry_point=config_dict.get("EntryPoint", ""),
        uses_tcp_ip=bool(config_dict.get("usesTCP", False)),
        uses_udp=bool(config_dict.get("usesUDP", False)),
        uses_layer_2=bool(config_dict.get("usesLayer2", False)),
        version=config_dict.get("ParsnipVersion") or "1.0",
        short_description=config_dict.get("protocolShortDescription"),
        long_description=config_dict.get("protocolLongDescription"),
        conversion_file=config_dict.get("conversionFile") or None,
        signature_file=config_dict.get("signatureFile") or None,
    )
    config.port_tuples = port_tuple_rows
    db.session.add(config)
    db.session.flush()

    for user_type_dict in config_dict.get("CustomFieldTypes", []) or []:
        db.session.add(UserType(
            type_name=user_type_dict.get("name"),
            func_name=user_type_dict.get("interpretingFunction"),
            return_type=user_type_dict.get("returnType"),
            configuration_id=config.id,
        ))

    # "general" scope is authoritative — always present. Only create extras.
    general_scope = Scope(name="general", configuration_id=config.id)
    db.session.add(general_scope)
    db.session.flush()

    for scope_name in scope_names:
        if scope_name == "general":
            continue
        db.session.add(Scope(name=scope_name, configuration_id=config.id))
    db.session.flush()

    return config


def _scope_id_map(config: Configuration) -> Dict[str, int]:
    return {scope.name: scope.id for scope in config.scopes}


def _materialize_enums(
    parser: Parser, scope_name: str, scope_id: int, enum_defs: List[Dict[str, Any]]
) -> None:
    for enum_def in enum_defs:
        values = []
        for field in enum_def.get("fields", []) or []:
            value_number = coerce_enum_value_number(field.get("value"))
            if value_number is None:
                raise ImportError(
                    (
                        f"enum '{enum_def.get('name')}' field "
                        f"'{field.get('name')}' value must be an integer"
                    ),
                    status=400,
                    details={
                        "enum": enum_def.get("name"),
                        "field": field.get("name"),
                        "value": field.get("value"),
                    },
                )
            if value_number < 0:
                raise ImportError(
                    (
                        f"enum '{enum_def.get('name')}' field "
                        f"'{field.get('name')}' value must be greater than or "
                        "equal to 0"
                    ),
                    status=400,
                    details={
                        "enum": enum_def.get("name"),
                        "field": field.get("name"),
                        "value": field.get("value"),
                    },
                )
            if value_number > MAX_ENUM_VALUE:
                raise ImportError(
                    (
                        f"enum '{enum_def.get('name')}' field "
                        f"'{field.get('name')}' value must fit within an "
                        f"unsigned 64-bit integer (0 through {MAX_ENUM_VALUE})"
                    ),
                    status=400,
                    details={
                        "enum": enum_def.get("name"),
                        "field": field.get("name"),
                        "value": field.get("value"),
                    },
                )
            values.append(EnumValue(
                field_name=field.get("name"),
                field_value=value_number,
                log_value=field.get("loggingValue") or field.get("name"),
                field_note=field.get("notes", "") or "",
            ))
        for ev in values:
            db.session.add(ev)
        db.session.flush()

        enum_row = Enum(
            parser_id=parser.id,
            scope_id=scope_id,
            name=enum_def["name"],
            reference=enum_def.get("reference", "") or "",
            note=enum_def.get("notes", "") or "",
            size=enum_def["size"],
            endianness="big",
        )
        enum_row.values = values
        db.session.add(enum_row)
    db.session.flush()


def _materialize_bitfields(
    parser: Parser, scope_name: str, scope_id: int, bf_defs: List[Dict[str, Any]]
) -> None:
    for bf_def in bf_defs:
        fields = []
        for field_def in bf_def.get("fields", []) or []:
            start_bit, end_bit = _parse_bits(field_def.get("bits", "0"))
            fields.append(BitfieldField(
                field_name=field_def["name"],
                field_description=field_def.get("description", "") or "",
                field_note=field_def.get("notes", "") or "",
                field_type=field_def["type"],
                reference_type=field_def.get("referenceType") or "",
                starting_bit=start_bit,
                ending_bit=end_bit,
            ))
        for f in fields:
            db.session.add(f)
        db.session.flush()

        bf_row = Bitfield(
            parser_id=parser.id,
            scope_id=scope_id,
            bitfield_name=bf_def["name"],
            bitfield_size=bf_def["size"],
            endianness="big",
            bitfield_note=bf_def.get("notes", "") or "",
            bitfield_reference=bf_def.get("reference", "") or "",
        )
        bf_row.fields = fields
        db.session.add(bf_row)
    db.session.flush()


def _build_inputs(field_def: Dict[str, Any]) -> List[Input]:
    """Materialize singular 'input' + plural 'inputs' + 'additionalInputs' into Input rows."""
    rows: List[Input] = []

    def _mk(inp, is_additional):
        row = Input(
            source=inp["source"],
            is_additional=is_additional,
            minus=inp.get("minus"),
        )
        rows.append(row)

    singular = field_def.get("input")
    if singular:
        _mk(singular, False)
    for inp in field_def.get("inputs", []) or []:
        _mk(inp, False)
    for inp in field_def.get("additionalInputs", []) or []:
        _mk(inp, True)
    return rows


def _build_until(field_def: Dict[str, Any]) -> Optional[UntilConditional]:
    until = field_def.get("until")
    if not until:
        return None
    return UntilConditional(
        condition_type=until.get("conditionType"),
        indicator=until.get("indicator"),
        minus=until.get("minus"),
    )


def _build_conditional(field_def: Dict[str, Any]) -> Optional[ConditionalField]:
    data = field_def.get("conditional")
    if not data:
        return None

    if isinstance(data, dict) and "or" in data:
        tuples, cond_and, cond_or = data["or"], False, True
    elif isinstance(data, dict) and "and" in data:
        tuples, cond_and, cond_or = data["and"], True, False
    else:
        tuples, cond_and, cond_or = [data], False, False

    cf = ConditionalField(conditional_and=cond_and, conditional_or=cond_or)
    for tup in tuples:
        value = tup.get("value")
        ct = ConditionalTuple(
            indicator=tup.get("indicator", ""),
            operator=tup.get("operator", ""),
            value=str(value) if value is not None else "",
        )
        cf.conditional_tuples.append(ct)
    return cf


def _materialize_objects(
    parser: Parser, scope_name: str, scope_id: int, obj_defs: List[Dict[str, Any]]
) -> None:
    for obj_def in obj_defs:
        obj_row = Object(
            parser_id=parser.id,
            scope_id=scope_id,
            name=obj_def["name"],
            reference=obj_def.get("reference", "") or "",
            note=obj_def.get("notes", "") or "",
            log_independently=bool(obj_def.get("logIndependently", False)),
            log_with_parent=bool(obj_def.get("logWithParent", False)),
        )
        db.session.add(obj_row)
        db.session.flush()

        for offset, field_def in enumerate(obj_def.get("fields", []) or []):
            raw_type = field_def["type"]
            api_type = _map_field_type(raw_type)

            ref_scope = field_def.get("scope") or None
            if not ref_scope and api_type in _COMPLEX_TYPES:
                ref_scope = scope_name

            field_row = ObjectField(
                object_id=obj_row.id,
                offset=offset,
                name=field_def["name"],
                description=field_def.get("description", "") or "",
                notes=field_def.get("notes", "") or "",
                type=api_type,
                size=field_def.get("size"),
                reference_type=field_def.get("referenceType") or None,
                element_type=field_def.get("elementType") or None,
                reference_scope=ref_scope,
            )
            db.session.add(field_row)
            db.session.flush()

            for inp in _build_inputs(field_def):
                inp.object_field_id = field_row.id
                db.session.add(inp)

            until = _build_until(field_def)
            if until:
                until.object_field_id = field_row.id
                db.session.add(until)

            cond = _build_conditional(field_def)
            if cond:
                cond.object_field_id = field_row.id
                db.session.add(cond)

        # Dependencies are fresh rows per object (matches seeder semantics).
        for dep_def in obj_def.get("dependsOn", []) or []:
            dep = Dependency(
                name=dep_def.get("name"),
                type=dep_def.get("type"),
                size=dep_def.get("size"),
                reference_type=dep_def.get("referenceType"),
                scope=dep_def.get("scope"),
            )
            db.session.add(dep)
            db.session.flush()
            obj_row.depends_on.append(dep)
    db.session.flush()


def _build_switch_action(action_def: Dict[str, Any]) -> SwitchAction:
    action_type = _map_field_type(action_def.get("type"))
    element_type = _map_field_type(action_def.get("elementType")) if action_def.get("elementType") else None

    until = action_def.get("until") or {}
    action = SwitchAction(
        action_name=action_def.get("name"),
        action_type=action_type,
        reference_type=action_def.get("referenceType"),
        scope=action_def.get("scope"),
        size=action_def.get("size"),
        element_type=element_type,
        until_condition_type=until.get("conditionType") if until else None,
        until_indicator=until.get("indicator") if until else None,
        until_minus=until.get("minus") if until else None,
    )
    db.session.add(action)
    db.session.flush()

    for inp in action_def.get("inputs", []) or []:
        db.session.add(Input(
            source=inp["source"],
            is_additional=False,
            minus=inp.get("minus"),
            switch_action_id=action.id,
        ))
    return action


def _materialize_switches(
    parser: Parser, scope_name: str, scope_id: int, sw_defs: List[Dict[str, Any]]
) -> None:
    for sw_def in sw_defs:
        options = []
        for opt_def in sw_def.get("options", []) or []:
            action_id = None
            if opt_def.get("action"):
                action = _build_switch_action(opt_def["action"])
                action_id = action.id
            opt = SwitchOption(
                value=str(opt_def.get("value")) if opt_def.get("value") is not None else "",
                action_id=action_id,
            )
            db.session.add(opt)
            options.append(opt)
        db.session.flush()

        default_action_id = None
        if sw_def.get("default"):
            default_action_id = _build_switch_action(sw_def["default"]).id

        sw_row = Switch(
            parser_id=parser.id,
            scope_id=scope_id,
            name=sw_def["name"],
            default_action_id=default_action_id,
        )
        db.session.add(sw_row)
        db.session.flush()

        for opt in options:
            opt.switch_id = sw_row.id

        def _attach_dep(dep_def):
            dep = Dependency(
                name=dep_def.get("name"),
                type=dep_def.get("type"),
                size=dep_def.get("size"),
                reference_type=dep_def.get("referenceType"),
                scope=dep_def.get("scope"),
            )
            db.session.add(dep)
            db.session.flush()
            sw_row.dependencies.append(dep)

        primary = sw_def.get("dependsOn")
        if primary:
            _attach_dep(primary)
        for dep_def in sw_def.get("additionalDependsOn", []) or []:
            _attach_dep(dep_def)
    db.session.flush()


def materialize_il_bundle(
    bundle: Dict[str, Dict[str, Any]],
    parser_name_override: Optional[str] = None,
    on_conflict: str = "error",
) -> Tuple[Parser, Dict[str, int]]:
    """Create a full parser row tree from a parsed PIL bundle.

    Runs inside the current SQLAlchemy session; the caller is responsible for
    ``db.session.commit()`` on success and ``db.session.rollback()`` on failure.
    Raises ``ImportError`` on structural problems.
    """
    if on_conflict not in {"error", "rename", "replace"}:
        raise ImportError(f"unknown on_conflict mode: {on_conflict}", status=400)

    general = bundle.get("general") or {}
    config_dict = general.get("config.json")
    if not config_dict:
        raise ImportError("bundle is missing general/config.json", status=400)

    scope_names = config_dict.get("Scopes") or ["general"]
    if "general" not in scope_names:
        scope_names = ["general"] + list(scope_names)

    parser_name = parser_name_override or config_dict.get("Protocol")
    if not parser_name:
        raise ImportError("bundle config has no Protocol name", status=400)

    final_name = _resolve_on_conflict(parser_name, on_conflict)

    config = _materialize_config(config_dict, scope_names)
    parser = Parser(parser_name=final_name, configuration_id=config.id)
    db.session.add(parser)
    db.session.flush()

    scope_ids = _scope_id_map(config)

    # Order matches the seeder (enums → bitfields → objects → switches); "general" lands first.
    for scope_name in scope_names:
        scope_id = scope_ids.get(scope_name)
        if scope_id is None:
            continue
        files = bundle.get(scope_name) or {}
        _materialize_enums(parser, scope_name, scope_id, files.get("enums.json") or [])
        _materialize_bitfields(parser, scope_name, scope_id, files.get("bitfields.json") or [])

    for scope_name in scope_names:
        scope_id = scope_ids.get(scope_name)
        if scope_id is None:
            continue
        files = bundle.get(scope_name) or {}
        _materialize_objects(parser, scope_name, scope_id, files.get("objects.json") or [])

    for scope_name in scope_names:
        scope_id = scope_ids.get(scope_name)
        if scope_id is None:
            continue
        files = bundle.get(scope_name) or {}
        _materialize_switches(parser, scope_name, scope_id, files.get("switches.json") or [])

    db.session.flush()

    counts = {
        "enums": sum(1 for _ in parser.enums),
        "enum_values": sum(len(e.values) for e in parser.enums),
        "bitfields": sum(1 for _ in parser.bitfields),
        "bitfield_fields": sum(len(bf.fields) for bf in parser.bitfields),
        "objects": sum(1 for _ in parser.objects),
        "object_fields": sum(len(obj.fields) for obj in parser.objects),
        "dependencies": (
            sum(len(obj.depends_on) for obj in parser.objects)
            + sum(len(sw.dependencies) for sw in parser.switches)
        ),
        "switches": sum(1 for _ in parser.switches),
        "user_types": sum(1 for _ in config.user_types),
        "scopes": sum(1 for _ in config.scopes),
    }
    return parser, counts
