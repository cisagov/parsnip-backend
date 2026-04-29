from flask import Blueprint, jsonify, request

from models import db, Enum, EnumValue, Parser, enum_value_associations
from scope_utils import resolve_scope_id
from serializers import enum_docx_dict, enum_value_docx_dict, impacted_parsers_for_parser_id
from validators import (
    coerce_enum_value_number,
    enum_max_value_for_size,
    validate_enum_data,
    validate_enum_value_data,
)

enums_bp = Blueprint('enums', __name__)


ENUM_REQUIRED_FIELDS = ["name", "reference", "note", "size", "endianness"]
ENUM_VALUE_REQUIRED_FIELDS = ["field_value", "field_name", "log_value"]


def _normalize_enum_payload(data):
    if not isinstance(data, dict):
        return {}
    return {
        "name": data.get("enum_name"),
        "reference": data.get("enum_reference"),
        "note": data.get("enum_notes"),
        "size": data.get("enum_size"),
        "endianness": data.get("enum_endianness"),
        "scope_id": data.get("scope_id"),
    }


def _normalize_enum_value_payload(data):
    if not isinstance(data, dict):
        return {}
    normalized = {
        "field_name": data.get("enum_value_name"),
        "field_value": data.get("enum_value"),
        "log_value": data.get("enum_log_value"),
        "field_note": data.get("enum_value_note"),
    }
    # Coerce null → "" for field_note so UI-authored rows match seeder-authored
    # rows (baseline IL uses empty-string placeholders rather than null).
    if normalized.get("field_note") is None:
        normalized["field_note"] = ""
    if "enum_id" in data:
        normalized["enum_id"] = data.get("enum_id")
    return normalized


def _get_parser(parser_id):
    parser = Parser.query.get(parser_id)
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _get_enum(enum_id):
    enum = Enum.query.get(enum_id)
    if not enum:
        return None, (jsonify({"error": "Enum not found"}), 404)
    return enum, None


def _get_enum_value(value_id):
    val = EnumValue.query.get(value_id)
    if not val:
        return None, (jsonify({"error": "Enum value not found"}), 404)
    return val, None


def _enum_value_entry(value):
    return {
        "id": value.id,
        "name": value.field_name,
        "value": value.field_value,
    }


def _enum_value_payload_entry(payload):
    return {
        "id": payload.get("id"),
        "name": payload.get("field_name"),
        "value": payload.get("field_value"),
    }


def _enum_value_label(entry):
    name = entry.get("name") or "unnamed"
    value_id = entry.get("id")
    if value_id is None:
        return name
    return f"{name} (id {value_id})"


def _validate_enum_value_entries(enum_name, enum_size, entries):
    max_value = enum_max_value_for_size(enum_size)
    seen = {}
    for entry in entries:
        number = coerce_enum_value_number(entry.get("value"))
        if number is None:
            return jsonify({
                "error": (
                    f"Enum value '{_enum_value_label(entry)}' must be an integer"
                )
            }), 400
        if number < 0 or number > max_value:
            return jsonify({
                "error": (
                    f"Enum value '{_enum_value_label(entry)}' has value {number}, "
                    f"which is out of range for enum '{enum_name}' with size "
                    f"{enum_size}; expected 0 through {max_value}"
                )
            }), 400

        previous = seen.get(number)
        if previous is not None and previous.get("id") != entry.get("id"):
            return jsonify({
                "error": (
                    f"Enum '{enum_name}' has duplicate enum_value {number}: "
                    f"'{_enum_value_label(previous)}' and "
                    f"'{_enum_value_label(entry)}'"
                )
            }), 400
        seen[number] = entry

    return None


def _validate_enum_values(enum, values, *, extra_entries=None, exclude_value_id=None, size=None):
    entries = [
        _enum_value_entry(value)
        for value in values
        if exclude_value_id is None or value.id != exclude_value_id
    ]
    if extra_entries:
        entries.extend(extra_entries)
    return _validate_enum_value_entries(enum.name, size or enum.size, entries)


def _ensure_enum_parser(enum, parser):
    if enum.parser_id != parser.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    return None


def _create_enum_from_payload(payload, parser=None):
    error_response, error_code = validate_enum_data(
        payload,
        required_fields=ENUM_REQUIRED_FIELDS,
    )
    if error_response:
        return None, (jsonify(error_response), error_code)

    resolved_scope_id, scope_error = resolve_scope_id(payload.get("scope_id"), parser=parser)
    if scope_error:
        return None, scope_error

    if parser is not None:
        payload["parser_id"] = parser.id

    enum = Enum(
        name=payload["name"],
        reference=payload.get("reference"),
        note=payload.get("note"),
        size=payload.get("size"),
        endianness=payload.get("endianness"),
        parser_id=payload.get("parser_id"),
        scope_id=resolved_scope_id,
    )
    db.session.add(enum)
    db.session.flush()
    return enum, None


def _build_enum_update(enum, payload, *, validate_existing_values=True):
    merged = {
        "name": payload.get("name", enum.name),
        "reference": payload.get("reference", enum.reference),
        "note": payload.get("note", enum.note),
        "size": payload.get("size", enum.size),
        "endianness": payload.get("endianness", enum.endianness),
        "scope_id": payload.get("scope_id", enum.scope_id),
    }

    error_response, error_code = validate_enum_data(
        merged,
        required_fields=ENUM_REQUIRED_FIELDS,
    )
    if error_response:
        return None, (jsonify(error_response), error_code)

    resolved_scope_id, scope_error = resolve_scope_id(merged.get("scope_id"), parser=enum.parser)
    if scope_error:
        return None, scope_error

    if validate_existing_values:
        enum_value_error = _validate_enum_values(enum, enum.values, size=merged["size"])
        if enum_value_error:
            return None, enum_value_error

    enum.name = merged["name"]
    enum.reference = merged.get("reference")
    enum.note = merged.get("note")
    enum.size = merged.get("size")
    enum.endianness = merged.get("endianness")
    enum.scope_id = resolved_scope_id
    db.session.flush()
    return enum, None


def _build_enum_value_payload(payload, required_fields=None):
    error_response, error_code = validate_enum_value_data(
        payload,
        required_fields=required_fields or ENUM_VALUE_REQUIRED_FIELDS,
    )
    if error_response:
        return None, (jsonify(error_response), error_code)

    return payload, None


def _apply_enum_values(enum, enum_value_ids):
    if enum_value_ids is None:
        return None
    if not isinstance(enum_value_ids, list):
        return jsonify({"error": "enum_value_ids must be a list"}), 400
    if len(enum_value_ids) != len(set(enum_value_ids)):
        return jsonify({"error": "enum_value_ids must contain unique entries"}), 400

    values = EnumValue.query.filter(EnumValue.id.in_(enum_value_ids)).all() if enum_value_ids else []
    if len(values) != len(enum_value_ids):
        return jsonify({"error": "One or more enum values not found"}), 404

    enum_value_error = _validate_enum_values(enum, values)
    if enum_value_error:
        return enum_value_error

    db.session.execute(
        enum_value_associations.delete().where(
            enum_value_associations.c.enum_id == enum.id
        )
    )

    if enum_value_ids:
        db.session.execute(
            enum_value_associations.delete().where(
                enum_value_associations.c.enum_value_id.in_(enum_value_ids)
            )
        )
        db.session.execute(
            enum_value_associations.insert(),
            [
                {"enum_id": enum.id, "enum_value_id": value.id}
                for value in values
            ],
        )

    return None


def _associate_value_with_enum(enum, value):
    enum_value_error = _validate_enum_values(
        enum,
        enum.values,
        extra_entries=[_enum_value_entry(value)],
        exclude_value_id=value.id,
    )
    if enum_value_error:
        return enum_value_error

    db.session.execute(
        enum_value_associations.delete().where(
            enum_value_associations.c.enum_value_id == value.id
        )
    )
    db.session.execute(
        enum_value_associations.insert(),
        [{"enum_id": enum.id, "enum_value_id": value.id}],
    )
    return None


def _enum_ids_for_value(value_id):
    rows = (
        db.session.query(enum_value_associations.c.enum_id)
        .filter(enum_value_associations.c.enum_value_id == value_id)
        .all()
    )
    return [row[0] for row in rows]


@enums_bp.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify({
        "num_enums": len(enums),
        "enums": [enum_docx_dict(enum) for enum in enums],
    }), 200


@enums_bp.route('/enums', methods=['POST'])
def add_enum():
    data = request.get_json() or {}
    payload = _normalize_enum_payload(data)

    enum, error = _create_enum_from_payload(payload)
    if error:
        return error
    if "enum_value_ids" in data:
        error = _apply_enum_values(enum, data.get("enum_value_ids") or [])
        if error:
            db.session.rollback()
            return error

    db.session.commit()
    return jsonify({"enum_id": enum.id}), 201


@enums_bp.route('/enums/<int:enum_id>', methods=['GET'])
def get_enum(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error
    return jsonify(enum_docx_dict(enum)), 200


@enums_bp.route('/enums/<int:enum_id>', methods=['PUT'])
def update_enum(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_payload(data)
    enum, error = _build_enum_update(
        enum,
        payload,
        validate_existing_values="enum_value_ids" not in data,
    )
    if error:
        return error
    if "enum_value_ids" in data:
        error = _apply_enum_values(enum, data.get("enum_value_ids") or [])
        if error:
            db.session.rollback()
            return error

    db.session.commit()
    return '', 204


@enums_bp.route('/enums/<int:enum_id>', methods=['DELETE'])
def delete_enum(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error
    impacted = impacted_parsers_for_parser_id(enum.parser_id)
    db.session.delete(enum)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted}), 200


@enums_bp.route('/parsers/<int:parser_id>/enums', methods=['GET'])
def get_enums_for_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    enums = Enum.query.filter_by(parser_id=parser.id).all()
    return jsonify({
        "num_enums": len(enums),
        "enums": [enum_docx_dict(enum) for enum in enums],
    }), 200


@enums_bp.route('/parsers/<int:parser_id>/enums', methods=['POST'])
def add_enum_to_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_payload(data)

    enum, error = _create_enum_from_payload(payload, parser=parser)
    if error:
        return error
    if "enum_value_ids" in data:
        error = _apply_enum_values(enum, data.get("enum_value_ids") or [])
        if error:
            db.session.rollback()
            return error

    db.session.commit()
    return jsonify({"enum_id": enum.id}), 201


@enums_bp.route('/parsers/<int:parser_id>/enums', methods=['PUT'])
def associate_enum_with_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    enum_id = data.get("enum_id")
    if enum_id is None:
        return jsonify({"error": "enum_id is required"}), 400

    enum, error = _get_enum(enum_id)
    if error:
        return error

    enum.parser_id = parser.id
    db.session.commit()
    return '', 204


@enums_bp.route('/parsers/<int:parser_id>/enums', methods=['DELETE'])
def disassociate_enum_from_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    enum_id = data.get("enum_id")
    if enum_id is None:
        return jsonify({"error": "enum_id is required"}), 400

    enum, error = _get_enum(enum_id)
    if error:
        return error

    if enum.parser_id != parser.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 404

    enum.parser_id = None
    db.session.commit()
    return '', 204


@enums_bp.route('/enums/<int:enum_id>/enum_values', methods=['GET'])
def get_enum_values(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    values = enum.values
    return jsonify({
        "num_enum_values": len(values),
        "enum_values": [enum_value_docx_dict(val) for val in values],
    }), 200


@enums_bp.route('/enums/<int:enum_id>/enum_values', methods=['POST'])
def add_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_value_payload(data)
    payload, error = _build_enum_value_payload(
        payload,
        required_fields=ENUM_VALUE_REQUIRED_FIELDS,
    )
    if error:
        return error

    enum_value_error = _validate_enum_values(
        enum,
        enum.values,
        extra_entries=[_enum_value_payload_entry(payload)],
    )
    if enum_value_error:
        return enum_value_error

    new_value = EnumValue(
        field_name=payload["field_name"],
        field_value=payload.get("field_value"),
        log_value=payload.get("log_value"),
        field_note=payload.get("field_note"),
    )
    db.session.add(new_value)
    db.session.flush()
    error = _associate_value_with_enum(enum, new_value)
    if error:
        db.session.rollback()
        return error
    db.session.commit()
    return jsonify({"enum_value_id": new_value.id}), 201


@enums_bp.route('/enums/<int:enum_id>/enum_values', methods=['PUT'])
def associate_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    value_id = data.get("enum_value_id")
    if value_id is None:
        return jsonify({"error": "enum_value_id is required"}), 400

    val, error = _get_enum_value(value_id)
    if error:
        return error

    error = _associate_value_with_enum(enum, val)
    if error:
        return error
    db.session.commit()
    return '', 204


@enums_bp.route('/enums/<int:enum_id>/enum_values', methods=['DELETE'])
def disassociate_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    value_id = data.get("enum_value_id")
    if value_id is None:
        return jsonify({"error": "enum_value_id is required"}), 400

    val, error = _get_enum_value(value_id)
    if error:
        return error

    association = (
        db.session.query(enum_value_associations.c.enum_value_id)
        .filter(enum_value_associations.c.enum_id == enum_id)
        .filter(enum_value_associations.c.enum_value_id == value_id)
        .first()
    )
    if not association:
        return jsonify({"error": "Enum value not associated with this enum"}), 404

    db.session.execute(
        enum_value_associations.delete()
        .where(enum_value_associations.c.enum_id == enum_id)
        .where(enum_value_associations.c.enum_value_id == value_id)
    )
    db.session.commit()
    return '', 204


@enums_bp.route('/enum_values', methods=['GET'])
def list_enum_values():
    values = EnumValue.query.all()
    return jsonify({
        "num_enum_values": len(values),
        "enum_values": [enum_value_docx_dict(val) for val in values],
    }), 200


@enums_bp.route('/enum_values', methods=['POST'])
def create_enum_value():
    data = request.get_json() or {}
    payload = _normalize_enum_value_payload(data)
    payload, error = _build_enum_value_payload(
        payload,
        required_fields=ENUM_VALUE_REQUIRED_FIELDS,
    )
    if error:
        return error

    new_value = EnumValue(
        field_name=payload["field_name"],
        field_value=payload.get("field_value"),
        log_value=payload.get("log_value"),
        field_note=payload.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"enum_value_id": new_value.id}), 201


@enums_bp.route('/enum_values/<int:value_id>', methods=['GET'])
def get_enum_value(value_id):
    val, error = _get_enum_value(value_id)
    if error:
        return error
    return jsonify(enum_value_docx_dict(val)), 200


@enums_bp.route('/enum_values/<int:value_id>', methods=['PUT'])
def update_enum_value(value_id):
    val, error = _get_enum_value(value_id)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_value_payload(data)
    merged = {
        "field_name": payload.get("field_name", val.field_name),
        "field_value": payload.get("field_value", val.field_value),
        "log_value": payload.get("log_value", val.log_value),
        "field_note": payload.get("field_note", val.field_note),
    }
    if "enum_id" in payload:
        merged["enum_id"] = payload["enum_id"]

    error_response, error_code = validate_enum_value_data(
        merged,
        required_fields=ENUM_VALUE_REQUIRED_FIELDS,
    )
    if error_response:
        return jsonify(error_response), error_code

    for enum_id in _enum_ids_for_value(val.id):
        enum = Enum.query.get(enum_id)
        if enum is None:
            continue
        enum_value_error = _validate_enum_values(
            enum,
            enum.values,
            extra_entries=[_enum_value_payload_entry({**merged, "id": val.id})],
            exclude_value_id=val.id,
        )
        if enum_value_error:
            return enum_value_error

    val.field_name = merged.get("field_name")
    val.field_value = merged.get("field_value")
    val.log_value = merged.get("log_value")
    val.field_note = merged.get("field_note")
    db.session.commit()
    return '', 204


@enums_bp.route('/enum_values/<int:value_id>', methods=['DELETE'])
def delete_enum_value(value_id):
    val, error = _get_enum_value(value_id)
    if error:
        return error
    impacted = _enum_ids_for_value(val.id)
    db.session.delete(val)
    db.session.commit()
    return jsonify({"impacted_enum_ids": impacted}), 200
