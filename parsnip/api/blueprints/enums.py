from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Enum, EnumValue, Configuration
from validators import validate_enum_data, validate_enum_value_data

enums_bp = Blueprint('enums', __name__)

# Legacy global endpoint (for backwards compatibility during migration)
@enums_bp.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify([enum.as_dict() for enum in enums]), 200

# NEW: Parser-scoped endpoints
@enums_bp.route('/configurations/<string:parser_name>/enums', methods=['GET'])
def get_enums_for_parser(parser_name):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    enums = Enum.query.filter_by(configuration_id=config.id).all()
    return jsonify([enum.as_dict() for enum in enums]), 200

@enums_bp.route('/enums/<int:id>', methods=['GET'])
def get_enum(id):
    enum = Enum.query.get(id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify(enum.as_dict()), 200

@enums_bp.route('/enums', methods=['POST'])
def add_enum():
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

# NEW: Parser-scoped create enum
@enums_bp.route('/configurations/<string:parser_name>/enums', methods=['POST'])
def add_enum_to_parser(parser_name):
    import logging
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
    enum = Enum.query.filter_by(id=id).first()
    if enum:
        db.session.delete(enum)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Enum not found"}), 404

@enums_bp.route('/enums/<int:id>', methods=['PUT'])
def update_enum(id):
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
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify([val.as_dict() for val in enum.values]), 200

@enums_bp.route('/enums/<int:enum_id>/values', methods=['POST'])
def add_enum_value(enum_id):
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

@enums_bp.route('/enums/download', methods=['GET'])
def download_enums_il():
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

# NEW: Parser-scoped download
@enums_bp.route('/configurations/<string:parser_name>/enums/download', methods=['GET'])
def download_parser_enums_il(parser_name):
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