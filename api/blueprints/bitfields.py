from flask import Blueprint, jsonify, request, send_file, Response
import json
import io
import zipfile

from models import db, Bitfield, BitfieldField, Configuration
from validators import validate_bitfield_data, validate_bitfield_field_data

bitfields_bp = Blueprint('bitfields', __name__)

@bitfields_bp.route('/bitfields', methods=['GET'])
def get_bitfields() -> tuple[Response, int]:
    """List all bitfields across configurations.

    Returns:
        tuple[flask.Response, int]: JSON array of bitfields and HTTP 200.
    """
    bitfields = Bitfield.query.all()
    return jsonify([bf.as_dict() for bf in bitfields]), 200

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields', methods=['GET'])
def get_bitfields_for_parser(parser_name: str) -> tuple[Response, int]:
    """List bitfields for a given configuration by parser name.

    Args:
        parser_name (str): Configuration parser name.

    Returns:
        tuple[flask.Response, int]: JSON array and HTTP 200, or error and HTTP 404.
    """
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfields = Bitfield.query.filter_by(configuration_id=config.id).all()
    return jsonify([bf.as_dict() for bf in bitfields]), 200

@bitfields_bp.route('/bitfields/<int:id>', methods=['GET'])
def get_bitfield(id):
    """Get a bitfield by id.

    Returns 200 with the bitfield or 404 if not found.
    """
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify(bitfield.as_dict()), 200

@bitfields_bp.route('/bitfields', methods=['POST'])
def add_bitfield():
    """Create a new bitfield (global).

    Expects JSON with at least 'bitfield_name' and 'bitfield_size'.
    Optionally 'endianness' (big|little), 'bitfield_reference', 'bitfield_note'.
    """
    data = request.get_json()
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield = Bitfield(
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('endianness'),
        configuration_id=data.get('configuration_id')
    )
    db.session.add(bitfield)
    db.session.commit()
    return jsonify({"message": f"Bitfield '{bitfield.bitfield_name}' created successfully", "id": bitfield.id}), 201

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields', methods=['POST'])
def add_bitfield_to_parser(parser_name):
    """Create a new bitfield associated to a configuration by parser name."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    data = request.get_json()
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield = Bitfield(
        configuration_id=config.id,
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('endianness')
    )
    db.session.add(bitfield)
    db.session.commit()
    return jsonify({"message": f"Bitfield '{bitfield.bitfield_name}' created successfully", "id": bitfield.id}), 201

@bitfields_bp.route('/bitfields/<int:id>', methods=['DELETE'])
def delete_bitfield(id):
    """Delete a bitfield and its fields. Returns 204 or 404."""
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    db.session.delete(bitfield)
    db.session.commit()
    return '', 204

@bitfields_bp.route('/bitfields/<int:id>', methods=['PUT'])
def update_bitfield(id):
    """Update a bitfield. Returns 200 on success or 404 if not found."""
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json()
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield.bitfield_name = data['bitfield_name']
    bitfield.bitfield_reference = data.get('bitfield_reference')
    bitfield.bitfield_note = data.get('bitfield_note')
    bitfield.bitfield_size = data['bitfield_size']
    bitfield.endianness = data.get('endianness')
    db.session.commit()
    return jsonify({"message": "Bitfield updated successfully"}), 200

@bitfields_bp.route('/bitfields/<int:bitfield_id>/fields', methods=['GET'])
def get_bitfield_fields(bitfield_id):
    """List fields for a bitfield by id. Returns 200 or 404."""
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify([field.as_dict() for field in bitfield.fields]), 200

@bitfields_bp.route('/bitfields/<int:bitfield_id>/fields', methods=['POST'])
def add_bitfield_field(bitfield_id):
    """Add a field to a bitfield.

    Preferred request: provide 'starting_bit' and optional 'ending_bit';
    server computes 'bit_range'. If 'bit_range' is provided, it must be
    'N' or 'N..M' (double-dot) per validator.
    """
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json()
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    # Calculate bit_range from starting_bit and ending_bit
    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)
    if starting_bit == ending_bit:
        bit_range = str(starting_bit)
    else:
        bit_range = f"{starting_bit}-{ending_bit}"

    field = BitfieldField(
        bitfield_id=bitfield_id,
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=bit_range,
        field_scope=data.get('field_scope')
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"message": "Bitfield field added successfully", "id": field.id}), 201

@bitfields_bp.route('/bitfields/download', methods=['GET'])
def download_bitfields_il():
    """Download all bitfields (custom keys) as a zip containing bitfields.json."""
    try:
        bitfields = Bitfield.query.all()
        bitfields_dict = [b.as_dict(custom_keys=True) for b in bitfields]
        il_content = json.dumps(bitfields_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"bitfields.json", il_content)
        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"bitfields.zip"
        )
    except Exception as e:
        return {"error": str(e)}, 500

@bitfields_bp.route('/bitfield-fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field(field_id):
    """Update a bitfield field.

    Recomputes bit_range from starting/ending bits if provided.
    Returns 200 or 404 if field not found.
    """
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    data = request.get_json()
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    field.field_name = data['field_name']
    field.field_description = data.get('field_description')
    field.field_note = data.get('field_note')
    field.field_type = data['field_type']
    field.reference_type = data.get('reference_type')
    
    # Update bit positions and recalculate bit_range
    starting_bit = data.get('starting_bit', field.starting_bit)
    ending_bit = data.get('ending_bit', field.ending_bit)
    field.starting_bit = starting_bit
    field.ending_bit = ending_bit
    
    if starting_bit == ending_bit:
        field.bit_range = str(starting_bit)
    else:
        field.bit_range = f"{starting_bit}-{ending_bit}"
    
    field.field_scope = data.get('field_scope')
    db.session.commit()
    return jsonify({"message": "Bitfield field updated"}), 200

@bitfields_bp.route('/bitfield-fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field(field_id):
    """Delete a bitfield field by id. Returns 204 or 404."""
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    db.session.delete(field)
    db.session.commit()
    return '', 204

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields/<int:bitfield_id>/fields', methods=['GET'])
def get_bitfield_fields_scoped(parser_name, bitfield_id):
    """List fields for a bitfield within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    
    # Verify bitfield belongs to this parser
    if bitfield.configuration_id != config.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 403
    
    return jsonify([field.as_dict() for field in bitfield.fields]), 200

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields/<int:bitfield_id>/fields', methods=['POST'])
def add_bitfield_field_scoped(parser_name, bitfield_id):
    """Add a field to a bitfield within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    
    # Verify bitfield belongs to this parser
    if bitfield.configuration_id != config.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 403
    
    data = request.get_json()
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    # Calculate bit_range from starting_bit and ending_bit
    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)
    if starting_bit == ending_bit:
        bit_range = str(starting_bit)
    else:
        bit_range = f"{starting_bit}-{ending_bit}"

    field = BitfieldField(
        bitfield_id=bitfield_id,
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=bit_range,
        field_scope=data.get('field_scope')
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"message": "Bitfield field added successfully", "id": field.id}), 201

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields/<int:bitfield_id>/fields/<int:field_id>', methods=['GET'])
def get_bitfield_field_scoped(parser_name, bitfield_id, field_id):
    """Get a single bitfield field in a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    
    # Verify bitfield belongs to this parser
    if bitfield.configuration_id != config.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 403
    
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    
    # Verify field belongs to this bitfield
    if field.bitfield_id != bitfield_id:
        return jsonify({"error": "Field does not belong to this bitfield"}), 403
    
    return jsonify(field.as_dict()), 200

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields/<int:bitfield_id>/fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field_scoped(parser_name, bitfield_id, field_id):
    """Update a bitfield field in a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    
    # Verify bitfield belongs to this parser
    if bitfield.configuration_id != config.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 403
    
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    
    # Verify field belongs to this bitfield
    if field.bitfield_id != bitfield_id:
        return jsonify({"error": "Field does not belong to this bitfield"}), 403
    
    data = request.get_json()
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    field.field_name = data['field_name']
    field.field_description = data.get('field_description')
    field.field_note = data.get('field_note')
    field.field_type = data['field_type']
    field.reference_type = data.get('reference_type')
    
    # Update bit positions and recalculate bit_range
    starting_bit = data.get('starting_bit', field.starting_bit)
    ending_bit = data.get('ending_bit', field.ending_bit)
    field.starting_bit = starting_bit
    field.ending_bit = ending_bit
    
    if starting_bit == ending_bit:
        field.bit_range = str(starting_bit)
    else:
        field.bit_range = f"{starting_bit}-{ending_bit}"
    
    field.field_scope = data.get('field_scope')
    db.session.commit()
    return jsonify({"message": "Bitfield field updated"}), 200

@bitfields_bp.route('/configurations/<string:parser_name>/bitfields/<int:bitfield_id>/fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field_scoped(parser_name, bitfield_id, field_id):
    """Delete a bitfield field in a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    
    # Verify bitfield belongs to this parser
    if bitfield.configuration_id != config.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 403
    
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    
    # Verify field belongs to this bitfield
    if field.bitfield_id != bitfield_id:
        return jsonify({"error": "Field does not belong to this bitfield"}), 403
    
    db.session.delete(field)
    db.session.commit()
    return '', 204
