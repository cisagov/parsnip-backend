from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Enum, EnumValue, Configuration
from validators import validate_enum_data, validate_enum_value_data

enums_bp = Blueprint('enums', __name__)

@enums_bp.route('/enums', methods=['GET'])
def get_enums():
    """List all enums across configurations. Returns 200."""
    enums = Enum.query.all()
    return jsonify([enum.as_dict() for enum in enums]), 200

@enums_bp.route('/configurations/<string:parser_name>/enums', methods=['GET'])
def get_enums_for_parser(parser_name):
    """List enums for a configuration by parser_name. Returns 200 or 404."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enums = Enum.query.filter_by(configuration_id=config.id).all()
    return jsonify([enum.as_dict() for enum in enums]), 200

@enums_bp.route('/enums/<int:id>', methods=['GET'])
def get_enum(id):
    """Get a single enum by id. Returns 200 or 404."""
    enum = Enum.query.get(id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify(enum.as_dict()), 200

@enums_bp.route('/enums', methods=['POST'])
def add_enum():
    """Create an enum (global). Returns 201 or 400 on validation error."""
    data = request.get_json()
    error_response, error_code = validate_enum_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_enum = Enum(
        name=data["name"],
        reference=data.get("reference"),
        note=data.get("note"),
        size=data.get("size", 0),
        configuration_id=data.get("configuration_id")
    )
    db.session.add(new_enum)
    db.session.commit()
    return jsonify({"message": f"Enum '{data['name']}' added successfully.", "id": new_enum.id}), 201

@enums_bp.route('/configurations/<string:parser_name>/enums', methods=['POST'])
def add_enum_to_parser(parser_name):
    """Create an enum scoped to a configuration by parser_name."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    data = request.get_json()
    logging.info(f"Received enum data: {data}")
    error_response, error_code = validate_enum_data(data)
    if error_response:
        logging.error(f"Validation failed: {error_response}")
        return jsonify(error_response), error_code

    new_enum = Enum(
        configuration_id=config.id,
        name=data["name"],
        reference=data.get("reference"),
        note=data.get("note"),
        size=data.get("size", 0),
    )
    db.session.add(new_enum)
    db.session.commit()
    return jsonify({"message": f"Enum '{data['name']}' added successfully.", "id": new_enum.id}), 201

@enums_bp.route('/enums/<int:id>', methods=['DELETE'])
def delete_enum(id):
    """Delete an enum by id. Returns 204 or 404."""
    enum = Enum.query.filter_by(id=id).first()
    if enum:
        db.session.delete(enum)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Enum not found"}), 404

@enums_bp.route('/enums/<int:id>', methods=['PUT'])
def update_enum(id):
    """Update an enum by id. Returns 200 or 404. Validates input."""
    data = request.get_json()
    enum = Enum.query.filter_by(id=id).first()
    error_response, error_code = validate_enum_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if enum:
        enum.name = data.get("name", enum.name)
        enum.reference = data.get("reference", enum.reference)
        enum.note = data.get("note", enum.note)
        enum.size = data.get("size", enum.size)
        db.session.commit()
        return jsonify({"message": "Enum updated successfully."}), 200
    return jsonify({"error": "Enum not found"}), 404

@enums_bp.route('/enums/<int:enum_id>/values', methods=['GET'])
def get_enum_values(enum_id):
    """List values for an enum. Returns 200 or 404."""
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify([val.as_dict() for val in enum.values]), 200

@enums_bp.route('/enums/<int:enum_id>/values', methods=['POST'])
def add_enum_value(enum_id):
    """Add a single enum value. Returns 201 or 400; 404 if enum missing."""
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404

    data = request.get_json()
    logging.info(f"Received enum value data: {data}")
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        logging.error(f"Validation error for enum value: {error_response}")
        return jsonify(error_response), error_code

    new_value = EnumValue(
        enum_id=enum_id,
        field_name=data["field_name"],
        field_value=data.get("field_value"),
        log_value=data.get("log_value"),
        field_note=data.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"message": "Enum value added successfully.", "id": new_value.id}), 201

@enums_bp.route('/enums/<int:enum_id>/values/bulk', methods=['POST'])
def bulk_add_enum_values(enum_id):
    """Bulk add enum values in one request. Validates all before insert."""
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404

    data = request.get_json()
    if not isinstance(data, dict) or 'values' not in data:
        return jsonify({"error": "Request must contain 'values' array"}), 400
    
    values_to_add = data['values']
    if not isinstance(values_to_add, list):
        return jsonify({"error": "'values' must be an array"}), 400
    
    if len(values_to_add) == 0:
        return jsonify({"error": "No values provided"}), 400
    
    # Validate all values first before inserting any
    validation_errors = []
    for i, value_data in enumerate(values_to_add):
        error_response, error_code = validate_enum_value_data(value_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some values",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field_names within the batch
    field_names = [v.get("field_name") for v in values_to_add]
    if len(field_names) != len(set(field_names)):
        return jsonify({"error": "Duplicate field names detected in import batch"}), 400
    
    # Check for duplicates with existing values
    existing_names = {v.field_name for v in enum.values}
    duplicates = [name for name in field_names if name in existing_names]
    if duplicates:
        return jsonify({
            "error": "Some field names already exist in this enum",
            "duplicates": duplicates
        }), 400
    
    # All validation passed, insert all values in a transaction
    try:
        new_values = []
        for value_data in values_to_add:
            new_value = EnumValue(
                enum_id=enum_id,
                field_name=value_data["field_name"],
                field_value=value_data.get("field_value"),
                log_value=value_data.get("log_value"),
                field_note=value_data.get("field_note"),
            )
            db.session.add(new_value)
            new_values.append(new_value)
        
        db.session.commit()
        logging.info(f"Successfully added {len(new_values)} enum values to enum {enum_id}")
        return jsonify({
            "message": f"Successfully imported {len(new_values)} enum values",
            "count": len(new_values),
            "ids": [v.id for v in new_values]
        }), 201
    
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error during bulk enum value import: {str(e)}")
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@enums_bp.route('/enums/download', methods=['GET'])
def download_enums_il():
    """Download all enums as a zip containing enums.json (custom export)."""
    try:
        enums = Enum.query.all()
        enums_dict = [e.as_dict(custom_keys=True) for e in enums]
        il_content = json.dumps(enums_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"enums.json", il_content)
        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"enums.zip"
        )
    except Exception as e:
        return {"error": str(e)}, 500

@enums_bp.route('/configurations/<string:parser_name>/enums/download', methods=['GET'])
def download_parser_enums_il(parser_name):
    """Download configuration-scoped enums as zip (custom export)."""
    try:
        config = Configuration.query.filter_by(parser_name=parser_name).first()
        if not config:
            return jsonify({"error": "Configuration not found"}), 404
        
        enums = Enum.query.filter_by(configuration_id=config.id).all()
        enums_dict = [e.as_dict(custom_keys=True) for e in enums]
        il_content = json.dumps(enums_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"enums.json", il_content)
        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"{parser_name}_enums.zip"
        )
    except Exception as e:
        return {"error": str(e)}, 500

@enums_bp.route('/enumvalues/<int:id>', methods=['GET'])
def get_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404
    return jsonify(val.as_dict()), 200

@enums_bp.route('/enumvalues/<int:id>', methods=['PUT'])
def update_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        return jsonify(error_response), error_code

    val.field_name = data.get("field_name", val.field_name)
    val.field_value = data.get("field_value", val.field_value)
    val.log_value = data.get("log_value", val.log_value)
    val.field_note = data.get("field_note", val.field_note)
    db.session.commit()
    return jsonify({"message": "Enum value updated successfully."}), 200

@enums_bp.route('/enumvalues/<int:id>', methods=['DELETE'])
def delete_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404
    db.session.delete(val)
    db.session.commit()
    return '', 204

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values', methods=['GET'])
def get_enum_values_scoped(parser_name, enum_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    return jsonify([val.as_dict() for val in enum.values]), 200

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values', methods=['POST'])
def add_enum_value_scoped(parser_name, enum_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    data = request.get_json()
    logging.info(f"[{parser_name}] Received enum value data: {data}")
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        logging.error(f"[{parser_name}] Validation error for enum value: {error_response}")
        return jsonify(error_response), error_code

    new_value = EnumValue(
        enum_id=enum_id,
        field_name=data["field_name"],
        field_value=data.get("field_value"),
        log_value=data.get("log_value"),
        field_note=data.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    logging.info(f"[{parser_name}] Added enum value '{data['field_name']}' to enum {enum_id}")
    return jsonify({"message": "Enum value added successfully.", "id": new_value.id}), 201

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values/bulk', methods=['POST'])
def bulk_add_enum_values_scoped(parser_name, enum_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    data = request.get_json()
    if not isinstance(data, dict) or 'values' not in data:
        return jsonify({"error": "Request must contain 'values' array"}), 400
    
    values_to_add = data['values']
    if not isinstance(values_to_add, list):
        return jsonify({"error": "'values' must be an array"}), 400
    
    if len(values_to_add) == 0:
        return jsonify({"error": "No values provided"}), 400
    
    # Validate all values first before inserting any
    validation_errors = []
    for i, value_data in enumerate(values_to_add):
        error_response, error_code = validate_enum_value_data(value_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some values",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field_names within the batch
    field_names = [v.get("field_name") for v in values_to_add]
    if len(field_names) != len(set(field_names)):
        return jsonify({"error": "Duplicate field names detected in import batch"}), 400
    
    # Check for duplicates with existing values
    existing_names = {v.field_name for v in enum.values}
    duplicates = [name for name in field_names if name in existing_names]
    if duplicates:
        return jsonify({
            "error": "Some field names already exist in this enum",
            "duplicates": duplicates
        }), 400
    
    # All validation passed, insert all values in a transaction
    try:
        new_values = []
        for value_data in values_to_add:
            new_value = EnumValue(
                enum_id=enum_id,
                field_name=value_data["field_name"],
                field_value=value_data.get("field_value"),
                log_value=value_data.get("log_value"),
                field_note=value_data.get("field_note"),
            )
            db.session.add(new_value)
            new_values.append(new_value)
        
        db.session.commit()
        logging.info(f"[{parser_name}] Successfully added {len(new_values)} enum values to enum {enum_id}")
        return jsonify({
            "message": f"Successfully imported {len(new_values)} enum values",
            "count": len(new_values),
            "ids": [v.id for v in new_values]
        }), 201
    
    except Exception as e:
        db.session.rollback()
        logging.error(f"[{parser_name}] Error during bulk enum value import: {str(e)}")
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values/<int:value_id>', methods=['GET'])
def get_enum_value_scoped(parser_name, enum_id, value_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    val = EnumValue.query.get(value_id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404
    
    # Verify value belongs to this enum
    if val.enum_id != enum_id:
        return jsonify({"error": "Enum value does not belong to this enum"}), 403
    
    return jsonify(val.as_dict()), 200

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values/<int:value_id>', methods=['PUT'])
def update_enum_value_scoped(parser_name, enum_id, value_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    val = EnumValue.query.get(value_id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404
    
    # Verify value belongs to this enum
    if val.enum_id != enum_id:
        return jsonify({"error": "Enum value does not belong to this enum"}), 403
    
    data = request.get_json()
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        return jsonify(error_response), error_code

    val.field_name = data.get("field_name", val.field_name)
    val.field_value = data.get("field_value", val.field_value)
    val.log_value = data.get("log_value", val.log_value)
    val.field_note = data.get("field_note", val.field_note)
    db.session.commit()
    logging.info(f"[{parser_name}] Updated enum value {value_id}")
    return jsonify({"message": "Enum value updated successfully."}), 200

@enums_bp.route('/configurations/<string:parser_name>/enums/<int:enum_id>/values/<int:value_id>', methods=['DELETE'])
def delete_enum_value_scoped(parser_name, enum_id, value_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    
    # Verify enum belongs to this parser
    if enum.configuration_id != config.id:
        return jsonify({"error": "Enum does not belong to this parser"}), 403
    
    val = EnumValue.query.get(value_id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404
    
    # Verify value belongs to this enum
    if val.enum_id != enum_id:
        return jsonify({"error": "Enum value does not belong to this enum"}), 403
    
    db.session.delete(val)
    db.session.commit()
    logging.info(f"[{parser_name}] Deleted enum value {value_id}")
    return '', 204
