import io
import json
import zipfile

from flask import Blueprint, Response, jsonify, request

from blueprints.configuration_associations import _create_configuration
from models import db, Bitfield, Configuration, Enum, Object, Parser, Scope, Switch
from serializers import configuration_docx_dict, parser_docx_dict


parsers_bp = Blueprint('parsers', __name__)


def _get_parser(parser_id: int):
    parser = Parser.query.get(parser_id)
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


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
    parser, error = _get_parser(parser_id)
    if error:
        return error

    config = parser.configuration
    if not config:
        return jsonify({"error": "Parser has no configuration"}), 404

    # scope_id -> scope_name lookup for this configuration
    scope_map = {scope.id: scope.name for scope in config.scopes}
    scope_names = [scope.name for scope in config.scopes]

    # Pre-flatten all bitfield fields and object fields for reference-count queries
    all_bitfield_fields = [f for bf in parser.bitfields for f in bf.fields]
    all_object_fields   = [f for obj in parser.objects  for f in obj.fields]

    # Result: { scope_name: { "config.json": {...}, "enums.json": [...], ... } }
    # This mirrors the on-disk folder structure described in the comments above.
    result = {}

    for scope in config.scopes:
        scope_name = scope.name
        scope_id   = scope.id
        scope_result = {}

        # -----------------------------------------------------------------------
        # create config file — lives in the general scope folder only
        # -----------------------------------------------------------------------
        if scope_name == "general":
            scope_result["config.json"] = {
                "ParsnipVersion": config.version or "1.0",
                "Protocol": parser.parser_name,
                "protocolShortDescription": config.short_description or "",
                "protocolLongDescription":  config.long_description  or "",
                "Ports": [
                    {"protocol": pt.protocol, "port": pt.port}
                    for pt in config.port_tuples
                ],
                "usesTCP":    config.uses_tcp_ip,
                "usesUDP":    config.uses_udp,
                "usesLayer2": config.uses_layer_2,
                # NOTE: CustomFieldTypes maps to UserType records, but the
                # protocol-format schema for this field is not yet defined —
                # outputting an empty list until the mapping is clarified.
                "CustomFieldTypes": [],
                "EntryPoint": config.entry_point,
                "Scopes": scope_names,
            }

        # -----------------------------------------------------------------------
        # create enums file for this scope folder
        # -----------------------------------------------------------------------
        scope_enums = [e for e in parser.enums if e.scope_id == scope_id]
        if scope_enums:
            enums_json = []
            for enum in scope_enums:
                # Count bitfield fields that reference this enum by name
                ref_count = sum(
                    1 for f in all_bitfield_fields
                    if f.field_type == "enum" and f.reference_type == enum.name
                )
                fields = []
                for ev in enum.values:
                    # Enum values were stored as strings; convert back to int when possible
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
                enums_json.append({
                    "name":           enum.name,
                    "reference":      enum.reference or "",
                    "notes":          enum.note      or "",
                    "scope":          "",
                    "size":           enum.size,
                    "fields":         fields,
                    "referenceCount": ref_count,
                })
            scope_result["enums.json"] = enums_json

        # -----------------------------------------------------------------------
        # create bitfields file for this scope folder
        # -----------------------------------------------------------------------
        scope_bitfields = [b for b in parser.bitfields if b.scope_id == scope_id]
        if scope_bitfields:
            bitfields_json = []
            for bf in scope_bitfields:
                # Count object fields of type "bitfield" that reference this bitfield
                ref_count = sum(
                    1 for f in all_object_fields
                    if f.type == "bitfield" and f.reference_type == bf.bitfield_name
                )
                fields = []
                for f in bf.fields:
                    field_entry = {
                        "name":          f.field_name,
                        "description":   f.field_description or "",
                        "notes":         f.field_note        or "",
                        "type":          f.field_type,
                        "referenceType": f.reference_type or None,
                        "bits":          str(f.starting_bit) if f.starting_bit == f.ending_bit else f"{f.starting_bit}..{f.ending_bit}",
                    }
                    # Resolve the scope name of the referenced enum, if any
                    if f.reference_type:
                        ref_enum = next(
                            (e for e in parser.enums if e.name == f.reference_type),
                            None,
                        )
                        if ref_enum and ref_enum.scope_id in scope_map:
                            field_entry["scope"] = scope_map[ref_enum.scope_id]
                    fields.append(field_entry)
                bitfields_json.append({
                    "name":           bf.bitfield_name,
                    "reference":      bf.bitfield_reference or "",
                    "notes":          bf.bitfield_note      or "",
                    "size":           bf.bitfield_size,
                    "fields":         fields,
                    "referenceCount": ref_count,
                })
            scope_result["bitfields.json"] = bitfields_json

        # -----------------------------------------------------------------------
        # create objects file for this scope folder
        # -----------------------------------------------------------------------
        scope_objects = [o for o in parser.objects if o.scope_id == scope_id]
        if scope_objects:
            objects_json = []
            for obj in scope_objects:
                # Count object fields of type "object" that reference this object
                ref_count = sum(
                    1 for f in all_object_fields
                    if f.type == "object" and f.reference_type == obj.name
                )
                depends_on = [
                    {"name": dep.name, "type": dep.type, "size": dep.size}
                    for dep in obj.depends_on
                ]
                fields_out = []
                for f in sorted(obj.fields, key=lambda x: x.offset):
                    # Reverse-map API types back to protocol types.
                    # NOTE: "addr" was mapped to "bytes" during seeding and cannot
                    # be recovered — fields originally typed "addr" will appear as
                    # "bytes" in the generated IL.
                    proto_type = "bits" if f.type == "bitfield" else f.type

                    field_entry = {
                        "name":        f.name,
                        "description": f.description or "",
                        "notes":       f.notes       or "",
                        "type":        proto_type,
                    }
                    if f.reference_type:
                        field_entry["referenceType"] = f.reference_type
                    if f.reference_scope:
                        field_entry["scope"] = f.reference_scope
                    if f.size is not None:
                        field_entry["size"] = f.size
                    if f.element_type:
                        field_entry["elementType"] = f.element_type

                    # Inputs (primary inputs; additional inputs kept separate)
                    primary_inputs    = [i for i in f.input_items if not i.is_additional]
                    additional_inputs = [i for i in f.input_items if     i.is_additional]
                    if primary_inputs:
                        field_entry["inputs"] = [{"source": i.source} for i in primary_inputs]
                    if additional_inputs:
                        field_entry["additionalInputs"] = [{"source": i.source} for i in additional_inputs]

                    # Until conditional (list / bounded-bytes termination condition)
                    if f.until_conditionals:
                        until = f.until_conditionals[0]
                        until_entry = {
                            "conditionType": until.condition_type,
                            "indicator":     until.indicator,
                        }
                        if until.minus is not None:
                            until_entry["minus"] = until.minus
                        field_entry["until"] = until_entry

                    fields_out.append(field_entry)

                objects_json.append({
                    "name":             obj.name,
                    "reference":        obj.reference or "",
                    "notes":            obj.note      or "",
                    "scope":            "",
                    "logIndependently": obj.log_independently,
                    "logWithParent":    obj.log_with_parent,
                    "dependsOn":        depends_on,
                    "fields":           fields_out,
                    "referenceCount":   ref_count,
                })
            scope_result["objects.json"] = objects_json

        # -----------------------------------------------------------------------
        # create switches file for this scope folder (only when present)
        # -----------------------------------------------------------------------
        scope_switches = [s for s in parser.switches if s.scope_id == scope_id]
        if scope_switches:
            switches_json = []
            for sw in scope_switches:
                dependencies = [
                    {
                        "name":          dep.name,
                        "type":          dep.type,
                        "size":          dep.size,
                        "referenceType": dep.reference_type,
                        "scope":         dep.scope,
                    }
                    for dep in sw.dependencies
                ]
                options = []
                for opt in sw.options:
                    opt_entry = {"value": opt.value}
                    if opt.action:
                        opt_entry["action"] = {
                            "name":          opt.action.action_name,
                            "type":          opt.action.action_type,
                            "referenceType": opt.action.reference_type,
                            "scope":         opt.action.scope,
                        }
                    options.append(opt_entry)
                switches_json.append({
                    "name":         sw.name,
                    "dependencies": dependencies,
                    "options":      options,
                })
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
