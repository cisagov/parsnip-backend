from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile

from models import db, Bitfield, BitfieldField, Parser
from serializers import bitfield_docx_dict, bitfield_field_docx_dict, impacted_parsers_for_configuration_id
from validators import validate_bitfield_data, validate_bitfield_field_data

bitfields_bp = Blueprint('bitfields', __name__)


def _get_parser(parser_name: str):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _normalize_bitfield_payload(data: dict) -> dict:
    if "bitfield_endianness" in data and "endianness" not in data:
        data["endianness"] = data.get("bitfield_endianness")
    return data


def _normalize_bitfield_field_payload(data: dict) -> dict:
    mapping = {
        "bitfield_field_name": "field_name",
        "bitfield_field_description": "field_description",
        "bitfield_field_note": "field_note",
        "bitfield_field_type": "field_type",
        "bitfield_field_reference_type": "reference_type",
        "bitfield_field_starting_bit": "starting_bit",
        "bitfield_field_ending_bit": "ending_bit",
    }
    for src, dest in mapping.items():
        if src in data and dest not in data:
            data[dest] = data.get(src)
    return data


def _apply_bitfield_fields(bitfield: Bitfield, field_ids):
    if field_ids is None:
        return None
    if not isinstance(field_ids, list):
        return jsonify({"error": "bitfield_fields must be a list"}), 400

    fields = BitfieldField.query.filter(BitfieldField.id.in_(field_ids)).all() if field_ids else []
    if len(fields) != len(field_ids):
        return jsonify({"error": "One or more bitfield_fields not found"}), 404

    if field_ids:
        BitfieldField.query.filter(
            BitfieldField.bitfield_id == bitfield.id,
            ~BitfieldField.id.in_(field_ids),
        ).update({"bitfield_id": None}, synchronize_session=False)
    else:
        BitfieldField.query.filter(BitfieldField.bitfield_id == bitfield.id).update(
            {"bitfield_id": None}, synchronize_session=False
        )

    for field in fields:
        field.bitfield_id = bitfield.id

    return None


def _compute_bit_range(starting_bit, ending_bit):
    if starting_bit == ending_bit:
        return str(starting_bit)
    return f"{starting_bit}-{ending_bit}"


@bitfields_bp.route('/parsers/<string:parser_name>/bitfields', methods=['GET'])
def get_bitfields_for_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        bitfields = []
    else:
        bitfields = Bitfield.query.filter_by(configuration_id=parser.configuration_id).all()

    return jsonify({
        "num_bitfields": len(bitfields),
        "bitfields": [bitfield_docx_dict(bf) for bf in bitfields],
    }), 200


@bitfields_bp.route('/parsers/<string:parser_name>/bitfields', methods=['POST'])
def add_bitfield_to_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield = Bitfield(
        configuration_id=parser.configuration_id,
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('endianness'),
    )
    db.session.add(bitfield)
    db.session.flush()

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_fields'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"bitfield_id": bitfield.id}), 201


@bitfields_bp.route('/parsers/<string:parser_name>/bitfields', methods=['PUT'])
def associate_bitfield_with_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = request.get_json() or {}
    bitfield_id = data.get("bitfield_id")
    if bitfield_id is None:
        return jsonify({"error": "bitfield_id is required"}), 400

    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    bitfield.configuration_id = parser.configuration_id
    db.session.commit()
    return '', 204


@bitfields_bp.route('/parsers/<string:parser_name>/bitfields', methods=['DELETE'])
def disassociate_bitfield_from_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = request.get_json() or {}
    bitfield_id = data.get("bitfield_id")
    if bitfield_id is None:
        return jsonify({"error": "bitfield_id is required"}), 400

    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    if bitfield.configuration_id != parser.configuration_id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 404

    bitfield.configuration_id = None
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields', methods=['GET'])
def get_bitfields():
    bitfields = Bitfield.query.all()
    return jsonify({
        "num_bitfields": len(bitfields),
        "bitfields": [bitfield_docx_dict(bf) for bf in bitfields],
    }), 200


@bitfields_bp.route('/bitfields', methods=['POST'])
def add_bitfield():
    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield = Bitfield(
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('endianness'),
        configuration_id=data.get('configuration_id'),
    )
    db.session.add(bitfield)
    db.session.flush()

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_fields'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"bitfield_id": bitfield.id}), 201


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['GET'])
def get_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify({
        "num_bitfields": 1,
        "bitfields": [bitfield_docx_dict(bitfield, include_id=False)],
    }), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['PUT'])
def update_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield.bitfield_name = data['bitfield_name']
    bitfield.bitfield_reference = data.get('bitfield_reference')
    bitfield.bitfield_note = data.get('bitfield_note')
    bitfield.bitfield_size = data['bitfield_size']
    bitfield.endianness = data.get('endianness')

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_fields'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['DELETE'])
def delete_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    impacted = impacted_parsers_for_configuration_id(bitfield.configuration_id)
    db.session.delete(bitfield)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['GET'])
def get_bitfield_fields(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify([bitfield_field_docx_dict(field) for field in bitfield.fields]), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['POST'])
def add_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)

    field = BitfieldField(
        bitfield_id=bitfield_id,
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=_compute_bit_range(starting_bit, ending_bit),
        field_scope=data.get('field_scope'),
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"bitfield_field_id": field.id}), 201


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['PUT'])
def associate_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("bitfield_field_id")
    if field_id is None:
        return jsonify({"error": "bitfield_field_id is required"}), 400

    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    field.bitfield_id = bitfield_id
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['DELETE'])
def disassociate_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("bitfield_field_id")
    if field_id is None:
        return jsonify({"error": "bitfield_field_id is required"}), 400

    field = BitfieldField.query.get(field_id)
    if not field or field.bitfield_id != bitfield_id:
        return jsonify({"error": "Bitfield field not associated with bitfield"}), 404

    field.bitfield_id = None
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfield_fields', methods=['GET'])
def list_bitfield_fields():
    fields = BitfieldField.query.all()
    return jsonify([bitfield_field_docx_dict(field) for field in fields]), 200


@bitfields_bp.route('/bitfield_fields', methods=['POST'])
def create_bitfield_field():
    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)

    field = BitfieldField(
        bitfield_id=data.get('bitfield_id'),
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=_compute_bit_range(starting_bit, ending_bit),
        field_scope=data.get('field_scope'),
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"bitfield_field_id": field.id}), 201


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['GET'])
def get_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    return jsonify(bitfield_field_docx_dict(field, include_id=False)), 200


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    field.field_name = data['field_name']
    field.field_description = data.get('field_description')
    field.field_note = data.get('field_note')
    field.field_type = data['field_type']
    field.reference_type = data.get('reference_type')

    starting_bit = data.get('starting_bit', field.starting_bit)
    ending_bit = data.get('ending_bit', field.ending_bit)
    field.starting_bit = starting_bit
    field.ending_bit = ending_bit
    field.bit_range = _compute_bit_range(starting_bit, ending_bit)
    field.field_scope = data.get('field_scope')

    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    impacted = []
    if field.bitfield_id is not None:
        impacted = [field.bitfield_id]

    db.session.delete(field)
    db.session.commit()
    return jsonify({"bitfields_impacted": impacted}), 200


@bitfields_bp.route('/bitfields/download', methods=['GET'])
def download_bitfields_il():
    try:
        bitfields = Bitfield.query.all()
        bitfields_dict = [b.as_dict(custom_keys=True) for b in bitfields]
        il_content = json.dumps(bitfields_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr("bitfields.json", il_content)
        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name="bitfields.zip",
        )
    except Exception as e:
        return {"error": str(e)}, 500
