from flask import Blueprint, jsonify, request

from models import db, Enum, EnumValue, Parser
from serializers import enum_docx_dict, enum_value_docx_dict, impacted_parsers_for_parser_id
from validators import validate_enum_data, validate_enum_value_data

enums_bp = Blueprint('enums', __name__)


def _normalize_enum_payload(data):
    if not isinstance(data, dict):
        return {}
    return {
        "name": data.get("enum_name") if "enum_name" in data else data.get("name"),
        "reference": data.get("enum_reference") if "enum_reference" in data else data.get("reference"),
        "note": data.get("enum_notes") if "enum_notes" in data else data.get("enun_notes") if "enun_notes" in data else data.get("note"),
        "size": data.get("enum_size") if "enum_size" in data else data.get("size"),
        "endianness": data.get("enum_endianness") if "enum_endianness" in data else data.get("endianness"),
        "parser_id": data.get("parser_id"),
    }


def _normalize_enum_value_payload(data):
    if not isinstance(data, dict):
        return {}
    return {
        "field_name": data.get("enum_field_name") if "enum_field_name" in data else data.get("field_name"),
        "field_value": data.get("enum_field_value") if "enum_field_value" in data else data.get("field_value"),
        "log_value": data.get("enum_log_value") if "enum_log_value" in data else data.get("log_value"),
        "field_note": data.get("enum_field_note") if "enum_field_note" in data else data.get("field_note"),
        "enum_id": data.get("enum_id"),
    }


def _get_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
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


def _ensure_enum_parser(enum, parser):
    if enum.parser_id != parser.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    return None


def _create_enum_from_payload(payload, parser_id=None):
    if parser_id is not None:
        payload["parser_id"] = parser_id

    error_response, error_code = validate_enum_data(payload)
    if error_response:
        return None, (jsonify(error_response), error_code)

    if payload.get("parser_id") is not None:
        parser = Parser.query.get(payload.get("parser_id"))
        if not parser:
            return None, (jsonify({"error": "Parser not found"}), 404)

    enum = Enum(
        name=payload["name"],
        reference=payload.get("reference"),
        note=payload.get("note"),
        size=payload.get("size"),
        endianness=payload.get("endianness"),
        parser_id=payload.get("parser_id"),
    )
    db.session.add(enum)
    db.session.commit()
    return enum, None


def _build_enum_update(enum, payload):
    merged = {
        "name": payload.get("name", enum.name),
        "reference": payload.get("reference", enum.reference),
        "note": payload.get("note", enum.note),
        "size": payload.get("size", enum.size),
        "endianness": payload.get("endianness", enum.endianness),
    }
    if "parser_id" in payload:
        merged["parser_id"] = payload.get("parser_id")

    error_response, error_code = validate_enum_data(merged)
    if error_response:
        return None, (jsonify(error_response), error_code)

    if "parser_id" in merged:
        if merged.get("parser_id") is not None:
            parser = Parser.query.get(merged.get("parser_id"))
            if not parser:
                return None, (jsonify({"error": "Parser not found"}), 404)
        enum.parser_id = merged.get("parser_id")

    enum.name = merged["name"]
    enum.reference = merged.get("reference")
    enum.note = merged.get("note")
    enum.size = merged.get("size")
    enum.endianness = merged.get("endianness")
    db.session.commit()
    return enum, None


def _build_enum_value_payload(payload, enum_id=None, require_enum_id=False):
    if enum_id is not None:
        payload["enum_id"] = enum_id

    if require_enum_id and payload.get("enum_id") is None:
        return None, (jsonify({"error": "enum_id is required"}), 400)

    if payload.get("enum_id") is not None:
        enum = Enum.query.get(payload.get("enum_id"))
        if not enum:
            return None, (jsonify({"error": "Enum not found"}), 404)

    error_response, error_code = validate_enum_value_data(payload)
    if error_response:
        return None, (jsonify(error_response), error_code)

    return payload, None


def _apply_enum_fields(enum, enum_field_ids):
    if not isinstance(enum_field_ids, list):
        return jsonify({"error": "enum_fields must be a list"}), 400

    if not enum_field_ids:
        EnumValue.query.filter(EnumValue.enum_id == enum.id).update(
            {"enum_id": None}, synchronize_session=False
        )
        return None

    values = EnumValue.query.filter(EnumValue.id.in_(enum_field_ids)).all() if enum_field_ids else []
    if len(values) != len(enum_field_ids):
        return jsonify({"error": "One or more enum values not found"}), 404

    EnumValue.query.filter(EnumValue.enum_id == enum.id, ~EnumValue.id.in_(enum_field_ids)).update(
        {"enum_id": None}, synchronize_session=False
    )
    for value in values:
        value.enum_id = enum.id
    return None


@enums_bp.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify({
        "number_of_enums": len(enums),
        "enums": [enum_docx_dict(enum) for enum in enums],
    }), 200


@enums_bp.route('/enums', methods=['POST'])
def add_enum():
    data = request.get_json() or {}
    payload = _normalize_enum_payload(data)

    enum, error = _create_enum_from_payload(payload)
    if error:
        return error
    if "enum_fields" in data:
        error = _apply_enum_fields(enum, data.get("enum_fields") or [])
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
    enum, error = _build_enum_update(enum, payload)
    if error:
        return error
    if "enum_fields" in data:
        error = _apply_enum_fields(enum, data.get("enum_fields") or [])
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
    return jsonify({"impacted_parsers": impacted}), 200


@enums_bp.route('/parsers/<string:parser_name>/enums', methods=['GET'])
def get_enums_for_parser(parser_name):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    enums = Enum.query.filter_by(parser_id=parser.id).all()
    return jsonify({
        "number_of_enums": len(enums),
        "enums": [enum_docx_dict(enum) for enum in enums],
    }), 200


@enums_bp.route('/parsers/<string:parser_name>/enums', methods=['POST'])
def add_enum_to_parser(parser_name):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_payload(data)

    enum, error = _create_enum_from_payload(payload, parser_id=parser.id)
    if error:
        return error
    if "enum_fields" in data:
        error = _apply_enum_fields(enum, data.get("enum_fields") or [])
        if error:
            db.session.rollback()
            return error

    db.session.commit()
    return jsonify({"enum_id": enum.id}), 201


@enums_bp.route('/parsers/<string:parser_name>/enums', methods=['PUT'])
def associate_enum_with_parser(parser_name):
    parser, error = _get_parser(parser_name)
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


@enums_bp.route('/parsers/<string:parser_name>/enums', methods=['DELETE'])
def disassociate_enum_from_parser(parser_name):
    parser, error = _get_parser(parser_name)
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


@enums_bp.route('/enums/<int:enum_id>/enumvalues', methods=['GET'])
def get_enum_values(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    values = EnumValue.query.filter_by(enum_id=enum.id).all()
    return jsonify({
        "number_of_values": len(values),
        "enums": [enum_value_docx_dict(val) for val in values],
    }), 200


@enums_bp.route('/enums/<int:enum_id>/enumvalues', methods=['POST'])
def add_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    payload = _normalize_enum_value_payload(data)
    payload, error = _build_enum_value_payload(payload, enum_id=enum.id, require_enum_id=True)
    if error:
        return error

    new_value = EnumValue(
        enum_id=enum.id,
        field_name=payload["field_name"],
        field_value=payload.get("field_value"),
        log_value=payload.get("log_value"),
        field_note=payload.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"enum_field_id": new_value.id}), 201


@enums_bp.route('/enums/<int:enum_id>/enumvalues', methods=['PUT'])
def associate_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    value_id = data.get("enum_field_id")
    if value_id is None:
        return jsonify({"error": "enum_field_id is required"}), 400

    val, error = _get_enum_value(value_id)
    if error:
        return error

    val.enum_id = enum.id
    db.session.commit()
    return '', 204


@enums_bp.route('/enums/<int:enum_id>/enumvalues', methods=['DELETE'])
def disassociate_enum_value(enum_id):
    enum, error = _get_enum(enum_id)
    if error:
        return error

    data = request.get_json() or {}
    value_id = data.get("enum_field_id")
    if value_id is None:
        return jsonify({"error": "enum_field_id is required"}), 400

    val, error = _get_enum_value(value_id)
    if error:
        return error

    if val.enum_id != enum.id:
        return jsonify({"error": "Enum value not associated with this enum"}), 404

    val.enum_id = None
    db.session.commit()
    return '', 204


@enums_bp.route('/enumvalues', methods=['GET'])
def list_enum_values():
    values = EnumValue.query.all()
    return jsonify({
        "number_of_values": len(values),
        "enums": [enum_value_docx_dict(val) for val in values],
    }), 200


@enums_bp.route('/enumvalues', methods=['POST'])
def create_enum_value():
    data = request.get_json() or {}
    payload = _normalize_enum_value_payload(data)
    payload, error = _build_enum_value_payload(payload)
    if error:
        return error

    new_value = EnumValue(
        enum_id=payload.get("enum_id"),
        field_name=payload["field_name"],
        field_value=payload.get("field_value"),
        log_value=payload.get("log_value"),
        field_note=payload.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"enum_field_id": new_value.id}), 201


@enums_bp.route('/enumvalues/<int:value_id>', methods=['GET'])
def get_enum_value(value_id):
    val, error = _get_enum_value(value_id)
    if error:
        return error
    return jsonify(enum_value_docx_dict(val)), 200


@enums_bp.route('/enumvalues/<int:value_id>', methods=['PUT'])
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

    error_response, error_code = validate_enum_value_data(merged)
    if error_response:
        return jsonify(error_response), error_code

    val.field_name = merged.get("field_name")
    val.field_value = merged.get("field_value")
    val.log_value = merged.get("log_value")
    val.field_note = merged.get("field_note")
    db.session.commit()
    return '', 204


@enums_bp.route('/enumvalues/<int:value_id>', methods=['DELETE'])
def delete_enum_value(value_id):
    val, error = _get_enum_value(value_id)
    if error:
        return error
    impacted = [val.enum_id] if val.enum_id is not None else []
    db.session.delete(val)
    db.session.commit()
    return jsonify({"enums_impacted": impacted}), 200

