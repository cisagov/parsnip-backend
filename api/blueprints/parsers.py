import io
import json
import os
import zipfile

import requests
from flask import Blueprint, Response, jsonify, request

from blueprints.configuration_associations import _create_configuration
from il_import import ImportError as IlImportError, materialize_il_bundle
from models import db, Bitfield, Configuration, Enum, Object, Parser, Switch
from serializers import configuration_docx_dict, parser_docx_dict


parsers_bp = Blueprint('parsers', __name__)


def _get_parser(parser_id: int):
    parser = Parser.query.get(parser_id)
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _normalize_type(type_name):
    if type_name == "bitfield":
        return "bits"
    return type_name


def _serialize_input(entry):
    data = {"source": entry.source}
    if entry.minus is not None:
        data["minus"] = entry.minus
    return data


def _coerce_conditional_value(value):
    # Conditional values are stored as strings (to accommodate symbolic enum
    # refs like "HART_IP_ENUM::MessageType::REQUEST"), but numeric comparisons
    # in the IL are authored as ints. Round-trip numeric strings back to ints.
    if value is None:
        return ""
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return value
    return value


def _serialize_conditional(field):
    if not field.conditional_fields:
        return None

    conditional = sorted(field.conditional_fields, key=lambda item: item.id)[0]
    tuples = []
    for entry in sorted(conditional.conditional_tuples, key=lambda item: item.id):
        tuples.append({
            "indicator": entry.indicator or "",
            "operator": entry.operator or "",
            "value": _coerce_conditional_value(entry.value),
        })

    if not tuples:
        return None
    # Single-tuple conditionals always emit bare in the IL baseline — the
    # and/or wrappers only appear when there are 2+ predicates to combine.
    if len(tuples) == 1:
        return tuples[0]
    if conditional.conditional_or:
        return {"or": tuples}
    if conditional.conditional_and:
        return {"and": tuples}
    return {"and": tuples}


def _serialize_until(condition_type, indicator, minus):
    if not condition_type:
        return None

    data = {"conditionType": condition_type}
    if indicator:
        data["indicator"] = indicator
    if minus is not None:
        data["minus"] = minus
    return data


def _resolve_reference_scope(reference_type, explicit_scope, type_name, lookups):
    if explicit_scope:
        return explicit_scope
    normalized_type = _normalize_type(type_name)
    if not reference_type or not normalized_type:
        return None
    return lookups.get(normalized_type, {}).get(reference_type)


def _serialize_dependency(dep, lookups):
    data = {
        "name": dep.name,
        "type": _normalize_type(dep.type),
    }
    if dep.size is not None:
        data["size"] = dep.size
    if dep.reference_type:
        data["referenceType"] = dep.reference_type
    scope = _resolve_reference_scope(dep.reference_type, dep.scope, dep.type, lookups)
    if scope:
        data["scope"] = scope
    return data


def _serialize_switch_action(action, lookups):
    data = {
        "name": action.action_name,
        "type": _normalize_type(action.action_type),
    }
    if action.reference_type:
        data["referenceType"] = action.reference_type
    scope = _resolve_reference_scope(
        action.reference_type,
        action.scope,
        action.element_type if _normalize_type(action.action_type) == "list" else action.action_type,
        lookups,
    )
    if scope:
        data["scope"] = scope
    if action.size is not None:
        data["size"] = action.size
    if action.element_type:
        data["elementType"] = _normalize_type(action.element_type)

    inputs = [_serialize_input(entry) for entry in sorted(action.input_items, key=lambda item: item.id)]
    if inputs:
        data["inputs"] = inputs

    until = _serialize_until(
        action.until_condition_type,
        action.until_indicator,
        action.until_minus,
    )
    if until:
        data["until"] = until

    return data


def _field_references(field, target_type, target_name):
    # referenceCount only includes direct type-matching refs; list.elementType
    # refs are excluded to match HART-IP baseline semantics.
    if field.reference_type != target_name:
        return False
    return _normalize_type(field.type) == target_type


def _action_references(action, target_type, target_name):
    if action.reference_type != target_name:
        return False
    return _normalize_type(action.action_type) == target_type


def _associate_parser_resources(parser, data):
    if "enum_ids" in data:
        enum_ids = data.get("enum_ids") or []
        if not isinstance(enum_ids, list):
            return jsonify({"error": "enum_ids must be a list"}), 400
        enums = Enum.query.filter(Enum.id.in_(enum_ids)).all() if enum_ids else []
        if len(enums) != len(enum_ids):
            return jsonify({"error": "One or more enums not found"}), 404
        Enum.query.filter(Enum.parser_id == parser.id, ~Enum.id.in_(enum_ids)).update(
            {"parser_id": None},
            synchronize_session=False,
        )
        for enum in enums:
            enum.parser_id = parser.id

    if "object_ids" in data:
        object_ids = data.get("object_ids") or []
        if not isinstance(object_ids, list):
            return jsonify({"error": "object_ids must be a list"}), 400
        objects = Object.query.filter(Object.id.in_(object_ids)).all() if object_ids else []
        if len(objects) != len(object_ids):
            return jsonify({"error": "One or more objects not found"}), 404
        Object.query.filter(Object.parser_id == parser.id, ~Object.id.in_(object_ids)).update(
            {"parser_id": None},
            synchronize_session=False,
        )
        for obj in objects:
            obj.parser_id = parser.id

    if "bitfield_ids" in data:
        bitfield_ids = data.get("bitfield_ids") or []
        if not isinstance(bitfield_ids, list):
            return jsonify({"error": "bitfield_ids must be a list"}), 400
        bitfields = Bitfield.query.filter(Bitfield.id.in_(bitfield_ids)).all() if bitfield_ids else []
        if len(bitfields) != len(bitfield_ids):
            return jsonify({"error": "One or more bitfields not found"}), 404
        Bitfield.query.filter(Bitfield.parser_id == parser.id, ~Bitfield.id.in_(bitfield_ids)).update(
            {"parser_id": None},
            synchronize_session=False,
        )
        for bitfield in bitfields:
            bitfield.parser_id = parser.id

    if "switch_ids" in data:
        switch_ids = data.get("switch_ids") or []
        if not isinstance(switch_ids, list):
            return jsonify({"error": "switch_ids must be a list"}), 400
        switches = Switch.query.filter(Switch.id.in_(switch_ids)).all() if switch_ids else []
        if len(switches) != len(switch_ids):
            return jsonify({"error": "One or more switches not found"}), 404
        Switch.query.filter(Switch.parser_id == parser.id, ~Switch.id.in_(switch_ids)).update(
            {"parser_id": None},
            synchronize_session=False,
        )
        for switch in switches:
            switch.parser_id = parser.id

    return None


@parsers_bp.route('/parsers', methods=['GET'])
def list_parsers():
    parsers = Parser.query.all()
    return jsonify({
        "num_parsers": len(parsers),
        "parsers": [parser_docx_dict(parser) for parser in parsers],
    }), 200


@parsers_bp.route('/parsers', methods=['POST'])
def create_parser():
    data = request.get_json() or {}
    parser_name = data.get('parser_name')
    if not parser_name or not isinstance(parser_name, str):
        return jsonify({"error": "parser_name is required"}), 400

    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if existing:
        return jsonify({"error": "Parser already exists"}), 409

    parser = Parser(parser_name=parser_name)
    if "configuration_id" in data:
        configuration_id = data.get("configuration_id")
        if configuration_id is not None:
            configuration = Configuration.query.get(configuration_id)
            if not configuration:
                return jsonify({"error": "Configuration not found"}), 404
        parser.configuration_id = configuration_id

    db.session.add(parser)
    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error

    db.session.commit()
    return jsonify({"parser_id": parser.id}), 201


@parsers_bp.route('/parsers/<int:parser_id>', methods=['GET'])
def get_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error
    return jsonify(parser_docx_dict(parser)), 200


@parsers_bp.route('/parsers/<int:parser_id>', methods=['PUT'])
def update_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    if "parser_name" not in data:
        return jsonify({"error": "parser_name is required"}), 400

    parser_name = data.get("parser_name")
    if not parser_name or not isinstance(parser_name, str):
        return jsonify({"error": "parser_name must be a string"}), 400

    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if existing and existing.id != parser.id:
        return jsonify({"error": "Parser already exists"}), 409
    parser.parser_name = parser_name

    if "configuration_id" in data:
        configuration_id = data.get("configuration_id")
        if configuration_id is not None:
            configuration = Configuration.query.get(configuration_id)
            if not configuration:
                return jsonify({"error": "Configuration not found"}), 404
        parser.configuration_id = configuration_id

    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error

    db.session.commit()
    return jsonify({"parser_id": parser.id}), 200


@parsers_bp.route('/parsers/<int:parser_id>', methods=['DELETE'])
def delete_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    db.session.delete(parser)
    db.session.commit()
    return '', 204


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['GET'])
def get_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 404

    config = Configuration.query.get(parser.configuration_id)
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    return jsonify(configuration_docx_dict(config)), 200


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['POST'])
def create_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is not None:
        return jsonify({"error": "Parser already has a configuration"}), 409

    config, error = _create_configuration(request.get_json() or {}, commit=False)
    if error:
        return error

    parser.configuration_id = config.id
    db.session.commit()
    return jsonify({"configuration_id": config.id}), 201


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['PUT'])
def associate_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    configuration_id = data.get("configuration_id")
    if configuration_id is None:
        return jsonify({"error": "configuration_id is required"}), 400

    configuration = Configuration.query.get(configuration_id)
    if not configuration:
        return jsonify({"error": "Configuration not found"}), 404

    parser.configuration_id = configuration.id
    db.session.commit()
    return '', 204


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['DELETE'])
def disassociate_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 404

    parser.configuration_id = None
    db.session.commit()
    return '', 204

@parsers_bp.route('/parsers/<int:parser_id>/generate_il', methods=['GET'])
def generate_intermediate_language(parser_id):
    """Export the parser's current state as the canonical .pil bundle (zip of scope/*.json IL files)."""
    parser, error = _get_parser(parser_id)
    if error:
        return error

    config = parser.configuration
    if not config:
        return jsonify({"error": "Parser has no configuration"}), 404

    # Preflight: fail fast on invalid graph/type state rather than emit
    # structurally broken IL. See il_preflight module for invariants.
    from il_preflight import run_preflight
    diagnostics, resolved_entry_point = run_preflight(parser)
    if diagnostics:
        return jsonify({
            "error": "IL preflight failed",
            "diagnostics": diagnostics,
        }), 422

    scope_map = {scope.id: scope.name for scope in config.scopes}
    scope_names = [scope.name for scope in config.scopes]
    reference_scope_lookups = {
        "enum": {entry.name: scope_map.get(entry.scope_id) for entry in parser.enums},
        "bits": {entry.bitfield_name: scope_map.get(entry.scope_id) for entry in parser.bitfields},
        "object": {entry.name: scope_map.get(entry.scope_id) for entry in parser.objects},
        "switch": {entry.name: scope_map.get(entry.scope_id) for entry in parser.switches},
    }
    all_bitfield_fields = [f for bf in parser.bitfields for f in bf.fields]
    all_object_fields = [f for obj in parser.objects for f in obj.fields]
    all_switch_actions = []
    for switch in parser.switches:
        for option in switch.options:
            if option.action:
                all_switch_actions.append(option.action)
        if switch.default_action:
            all_switch_actions.append(switch.default_action)

    result = {}

    for scope in config.scopes:
        scope_name = scope.name
        scope_id = scope.id
        scope_result = {}

        if scope_name == "general":
            scope_result["config.json"] = {
                "ParsnipVersion": config.version or "1.0",
                "Protocol": parser.parser_name,
                "protocolShortDescription": config.short_description or "",
                "protocolLongDescription": config.long_description or "",
                "Ports": [
                    {"protocol": pt.protocol, "port": pt.port}
                    for pt in config.port_tuples
                ],
                "usesTCP": config.uses_tcp_ip,
                "usesUDP": config.uses_udp,
                "usesLayer2": config.uses_layer_2,
                "conversionFile": config.conversion_file or "",
                "signatureFile": config.signature_file or "",
                "CustomFieldTypes": [
                    {
                        "name": user_type.type_name,
                        "interpretingFunction": user_type.func_name,
                        "returnType": user_type.return_type,
                    }
                    for user_type in sorted(config.user_types, key=lambda item: item.type_name or "")
                ],
                "EntryPoint": resolved_entry_point,
                "Scopes": scope_names,
            }

        scope_enums = sorted(
            (e for e in parser.enums if e.scope_id == scope_id),
            key=lambda e: e.name or "",
        )
        if scope_enums:
            enums_json = []
            for enum in scope_enums:
                ref_count = sum(
                    1 for f in all_bitfield_fields
                    if f.field_type == "enum" and f.reference_type == enum.name
                )
                ref_count += sum(
                    1 for f in all_object_fields
                    if _field_references(f, "enum", enum.name)
                )
                ref_count += sum(
                    1
                    for obj in parser.objects
                    for dep in obj.depends_on
                    if _normalize_type(dep.type) == "enum" and dep.reference_type == enum.name
                )
                ref_count += sum(
                    1
                    for switch in parser.switches
                    for dep in switch.dependencies
                    if _normalize_type(dep.type) == "enum" and dep.reference_type == enum.name
                )
                fields = []
                def _ev_sort_key(ev):
                    try:
                        return (0, int(ev.field_value))
                    except (TypeError, ValueError):
                        return (1, ev.field_value or "")
                for ev in sorted(enum.values, key=_ev_sort_key):
                    try:
                        val = int(ev.field_value)
                    except (TypeError, ValueError):
                        val = ev.field_value
                    fields.append({
                        "name":         ev.field_name,
                        "loggingValue": ev.log_value  or "",
                        "value":        val,
                        "notes":        ev.field_note or "",
                    })
                enum_entry = {
                    "name": enum.name,
                    "reference": enum.reference or "",
                    "notes": enum.note or "",
                    "size": enum.size,
                    "fields": fields,
                    "referenceCount": ref_count,
                }
                if scope_name != "general":
                    enum_entry["scope"] = scope_name
                enums_json.append(enum_entry)
            scope_result["enums.json"] = enums_json

        scope_bitfields = sorted(
            (b for b in parser.bitfields if b.scope_id == scope_id),
            key=lambda b: b.bitfield_name or "",
        )
        if scope_bitfields:
            bitfields_json = []
            for bf in scope_bitfields:
                ref_count = sum(
                    1 for f in all_object_fields
                    if _field_references(f, "bits", bf.bitfield_name)
                )
                fields = []
                for f in sorted(bf.fields, key=lambda x: (x.starting_bit if x.starting_bit is not None else 0, x.ending_bit if x.ending_bit is not None else 0)):
                    field_entry = {
                        "name": f.field_name,
                        "description": f.field_description or "",
                        "notes": f.field_note or "",
                        "type": f.field_type,
                        "referenceType": f.reference_type or None,
                        "bits": str(f.starting_bit) if f.starting_bit == f.ending_bit else f"{f.starting_bit}..{f.ending_bit}",
                    }
                    if f.reference_type:
                        ref_enum = next(
                            (e for e in parser.enums if e.name == f.reference_type),
                            None,
                        )
                        if ref_enum and ref_enum.scope_id in scope_map:
                            field_entry["scope"] = scope_map[ref_enum.scope_id]
                    fields.append(field_entry)
                bitfields_json.append({
                    "name": bf.bitfield_name,
                    "reference": bf.bitfield_reference or "",
                    "notes": bf.bitfield_note or "",
                    "size": bf.bitfield_size,
                    "fields": fields,
                    "referenceCount": ref_count,
                })
            scope_result["bitfields.json"] = bitfields_json

        scope_objects = sorted(
            (o for o in parser.objects if o.scope_id == scope_id),
            key=lambda o: o.name or "",
        )
        if scope_objects:
            objects_json = []
            for obj in scope_objects:
                ref_count = sum(
                    1 for f in all_object_fields
                    if _field_references(f, "object", obj.name)
                )
                ref_count += sum(
                    1 for action in all_switch_actions
                    if _action_references(action, "object", obj.name)
                )
                depends_on = [
                    _serialize_dependency(dep, reference_scope_lookups)
                    for dep in sorted(obj.depends_on, key=lambda item: item.id)
                ]
                fields_out = []
                for f in sorted(obj.fields, key=lambda x: x.offset):
                    proto_type = _normalize_type(f.type)

                    field_entry = {
                        "name": f.name,
                        "description": f.description or "",
                        "notes": f.notes or "",
                        "type": proto_type,
                    }
                    if f.reference_type:
                        field_entry["referenceType"] = f.reference_type
                    scope = _resolve_reference_scope(
                        f.reference_type,
                        f.reference_scope,
                        f.element_type if proto_type == "list" else proto_type,
                        reference_scope_lookups,
                    )
                    if scope:
                        field_entry["scope"] = scope
                    if f.size is not None:
                        field_entry["size"] = f.size
                    if f.element_type:
                        field_entry["elementType"] = _normalize_type(f.element_type)

                    primary_inputs = [
                        _serialize_input(entry)
                        for entry in sorted(f.input_items, key=lambda item: item.id)
                        if not entry.is_additional
                    ]
                    additional_inputs = [
                        _serialize_input(entry)
                        for entry in sorted(f.input_items, key=lambda item: item.id)
                        if entry.is_additional
                    ]
                    if primary_inputs:
                        if proto_type == "switch" and len(primary_inputs) == 1:
                            field_entry["input"] = primary_inputs[0]
                        else:
                            field_entry["inputs"] = primary_inputs
                    if additional_inputs:
                        field_entry["additionalInputs"] = additional_inputs

                    if f.until_conditionals:
                        until = f.until_conditionals[0]
                        until_entry = _serialize_until(
                            until.condition_type,
                            until.indicator,
                            until.minus,
                        )
                        if until_entry:
                            field_entry["until"] = until_entry

                    conditional_entry = _serialize_conditional(f)
                    if conditional_entry:
                        field_entry["conditional"] = conditional_entry

                    fields_out.append(field_entry)

                object_entry = {
                    "name": obj.name,
                    "reference": obj.reference or "",
                    "notes": obj.note or "",
                    "logIndependently": obj.log_independently,
                    "logWithParent": obj.log_with_parent,
                    "dependsOn": depends_on,
                    "fields": fields_out,
                    "referenceCount": ref_count,
                }
                if scope_name != "general":
                    object_entry["scope"] = scope_name
                objects_json.append(object_entry)
            scope_result["objects.json"] = objects_json

        scope_switches = sorted(
            (s for s in parser.switches if s.scope_id == scope_id),
            key=lambda s: s.name or "",
        )
        if scope_switches:
            switches_json = []
            for sw in scope_switches:
                ref_count = sum(
                    1 for f in all_object_fields
                    if _field_references(f, "switch", sw.name)
                )
                dependencies = sorted(sw.dependencies, key=lambda item: item.id)
                primary_dependency = None
                if dependencies:
                    primary_dependency = next(
                        (dep for dep in dependencies if _normalize_type(dep.type) == "enum"),
                        dependencies[0],
                    )
                additional_dependencies = [
                    dep for dep in dependencies
                    if primary_dependency is None or dep.id != primary_dependency.id
                ]
                options = []
                for opt in sorted(sw.options, key=lambda item: item.value or ""):
                    opt_entry = {"value": opt.value}
                    if opt.action:
                        opt_entry["action"] = _serialize_switch_action(opt.action, reference_scope_lookups)
                    options.append(opt_entry)

                switch_entry = {
                    "name": sw.name,
                    "options": options,
                    "referenceCount": ref_count,
                }
                if scope_name != "general":
                    switch_entry["scope"] = scope_name
                if primary_dependency:
                    switch_entry["dependsOn"] = _serialize_dependency(primary_dependency, reference_scope_lookups)
                if additional_dependencies:
                    switch_entry["additionalDependsOn"] = [
                        _serialize_dependency(dep, reference_scope_lookups)
                        for dep in additional_dependencies
                    ]
                if sw.default_action:
                    switch_entry["default"] = _serialize_switch_action(sw.default_action, reference_scope_lookups)

                switches_json.append(switch_entry)
            scope_result["switches.json"] = switches_json

        result[scope_name] = scope_result

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode='w', compression=zipfile.ZIP_DEFLATED) as zf:
        for scope_name, files in result.items():
            for filename, content in files.items():
                zf.writestr(
                    f"{scope_name}/{filename}",
                    json.dumps(content, indent=4),
                )
    buf.seek(0)

    zip_name = f"{parser.parser_name}.zip"
    return Response(
        buf.getvalue(),
        status=200,
        mimetype='application/zip',
        headers={"Content-Disposition": f"attachment; filename={zip_name}"},
    )


def _read_pil_bundle(file_storage) -> dict:
    """Read a .pil (zip) upload into the scope->filename->parsed-json bundle shape."""
    try:
        raw = file_storage.read()
    except Exception as exc:  # noqa: BLE001
        raise IlImportError(f"could not read upload: {exc}", status=400)

    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile as exc:
        raise IlImportError(f"upload is not a valid zip/pil: {exc}", status=400)

    bundle: dict = {}
    for info in zf.infolist():
        if info.is_dir():
            continue
        parts = info.filename.split("/")
        if len(parts) != 2:
            continue
        scope_name, filename = parts
        if not filename.endswith(".json"):
            continue
        try:
            payload = json.loads(zf.read(info).decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise IlImportError(
                f"malformed JSON in {info.filename}: {exc}",
                status=400,
            )
        bundle.setdefault(scope_name, {})[filename] = payload
    return bundle


@parsers_bp.route('/parsers/import', methods=['POST'])
def import_parser():
    """Materialize a .pil bundle into a new parser in a single transaction.

    Accepts ``multipart/form-data`` with a ``file`` part carrying the .pil zip.
    Optional ``on_conflict`` form field selects how to handle a duplicate
    parser name: ``error`` (default, 409), ``rename`` (append " (N)"), or
    ``replace`` (delete the existing parser first).
    """
    upload = request.files.get('file')
    if upload is None:
        return jsonify({"error": "file upload is required (multipart form field 'file')"}), 400

    on_conflict = (request.form.get('on_conflict') or 'error').lower()
    parser_name_override = request.form.get('parser_name') or None

    try:
        bundle = _read_pil_bundle(upload)
        parser, counts = materialize_il_bundle(
            bundle,
            parser_name_override=parser_name_override,
            on_conflict=on_conflict,
        )

        # Preflight catches invariant failures against the freshly-built graph.
        # Roll back before returning 422 so a structurally-broken import can't
        # leave orphaned rows behind.
        from il_preflight import run_preflight
        diagnostics, _ = run_preflight(parser)
        if diagnostics:
            db.session.rollback()
            return jsonify({
                "error": "IL preflight failed",
                "diagnostics": diagnostics,
            }), 422

        db.session.commit()
        return jsonify({
            "parser_id": parser.id,
            "parser_name": parser.parser_name,
            "configuration_id": parser.configuration_id,
            "counts": counts,
        }), 201

    except IlImportError as exc:
        db.session.rollback()
        payload = {"error": exc.message}
        if exc.details is not None:
            payload["details"] = exc.details
        return jsonify(payload), exc.status
    except Exception as exc:  # noqa: BLE001
        db.session.rollback()
        return jsonify({"error": f"import failed: {exc}"}), 500


COMPILER_SERVICE_URL = os.environ.get(
    "PARSNIP_COMPILER_SERVICE_URL",
    "http://parsnip-compiler-service:5001",
)


@parsers_bp.route('/parsers/compile', methods=['POST'])
def compile_parser_upload():
    """Stream a .pil upload through the compiler microservice.

    Accepts optional form field ``skip_spicyz=true`` to return raw source
    instead of the .hlto binary.
    """
    upload = request.files.get('file')
    if upload is None:
        return jsonify({"error": "file upload is required (multipart form field 'file')"}), 400

    skip_spicyz = request.form.get("skip_spicyz", "").lower() in ("1", "true", "yes")

    try:
        resp = requests.post(
            f"{COMPILER_SERVICE_URL}/compile",
            files={"file": (upload.filename or "bundle.pil", upload.stream, "application/octet-stream")},
            data={"skip_spicyz": "true" if skip_spicyz else "false"},
            stream=True,
            timeout=(10, 1800),
        )
    except requests.RequestException as exc:
        return jsonify({"error": "compiler service unreachable", "detail": str(exc)}), 502

    def _relay():
        try:
            for chunk in resp.iter_content(chunk_size=None):
                if chunk:
                    yield chunk
        finally:
            resp.close()

    mimetype = resp.headers.get('Content-Type', 'application/x-ndjson')
    return Response(_relay(), mimetype=mimetype, status=resp.status_code)

@parsers_bp.route('/parsers/<int:parser_id>/compile', methods=['POST'])
def compile_parser_by_id(parser_id):
    """Compile a parser that already lives in the DB — no manual IL export needed.

    Generates the IL bundle in-memory via the same logic as generate_il, then
    forwards it straight to the compiler microservice. Accepts an optional JSON
    body (or form field) ``skip_spicyz=true`` to get raw source instead of .hlto.

    Streams NDJSON exactly like POST /parsers/compile so the frontend can reuse
    the same event-handling path.
    """
    parser, error = _get_parser(parser_id)
    if error:
        return error

    config = parser.configuration
    if not config:
        return jsonify({"error": "Parser has no configuration"}), 404

    from il_preflight import run_preflight
    diagnostics, resolved_entry_point = run_preflight(parser)
    if diagnostics:
        return jsonify({"error": "IL preflight failed", "diagnostics": diagnostics}), 422

    # Determine skip_spicyz from either JSON body or form field.
    skip_spicyz = False
    if request.is_json:
        skip_spicyz = bool(request.get_json(silent=True) or {}).get("skip_spicyz", False)
    else:
        skip_spicyz = request.form.get("skip_spicyz", "").lower() in ("1", "true", "yes")

    # Re-use the generate_il logic to produce the zip bytes in-memory.
    il_response = generate_intermediate_language(parser_id)
    # generate_intermediate_language returns a Flask Response; extract bytes.
    if isinstance(il_response, tuple):
        # Error response — (Response, status) or (jsonify(...), status)
        return il_response
    if il_response.status_code != 200:
        return il_response

    pil_bytes = il_response.get_data()
    pil_filename = f"{parser.parser_name}.pil"

    try:
        resp = requests.post(
            f"{COMPILER_SERVICE_URL}/compile",
            files={"file": (pil_filename, pil_bytes, "application/octet-stream")},
            data={"skip_spicyz": "true" if skip_spicyz else "false"},
            stream=True,
            timeout=(10, 1800),
        )
    except requests.RequestException as exc:
        return jsonify({"error": "compiler service unreachable", "detail": str(exc)}), 502

    def _relay():
        try:
            for chunk in resp.iter_content(chunk_size=None):
                if chunk:
                    yield chunk
        finally:
            resp.close()

    mimetype = resp.headers.get('Content-Type', 'application/x-ndjson')
    return Response(_relay(), mimetype=mimetype, status=resp.status_code)
