from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Object, ObjectField, Dependency, Configuration
from validators import validate_object_field_data, validate_object_dependency_data

objects_bp = Blueprint('objects', __name__)

@objects_bp.route('/configurations/<string:parser_name>/objects', methods=['GET'])
def get_objects_for_parser(parser_name):
    """List object names for a configuration. Returns 200 or 404."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    objects = Object.query.filter_by(configuration_id=config.id).all()
    return jsonify([obj.name for obj in objects]), 200

@objects_bp.route('/configurations/<string:parser_name>/objects', methods=['POST'])
def add_object_to_parser(parser_name):
    """Create an object within a configuration context. Returns 201 or 404."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    data = request.get_json()
    
    new_object = Object(
        configuration_id=config.id,
        name=data["name"],
        reference=data.get("reference"),
        note=data.get("note"),
        log_independently=data.get("log_independently", False),
        log_with_parent=data.get("log_with_parent", True),
        endianness=data.get("endianness"),
        scope=data.get("scope", "general")
    )
    db.session.add(new_object)
    db.session.commit()
    return jsonify({"message": f"Object '{data['name']}' added successfully.", "id": new_object.id}), 201

@objects_bp.route('/configurations/<string:parser_name>/objects/download', methods=['GET'])
def download_objects_for_parser(parser_name):
    """Download configuration-scoped objects as zip (custom export)."""
    try:
        config = Configuration.query.filter_by(parser_name=parser_name).first()
        if not config:
            return jsonify({"error": "Configuration not found"}), 404
        
        objects = Object.query.filter_by(configuration_id=config.id).all()
        objects_dict = [obj.as_dict(custom_keys=True) for obj in objects]
        il_content = json.dumps(objects_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"objects.json", il_content)

        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"{parser_name}_objects.zip"
        )

    except Exception as e:
        logging.error(f"Error downloading objects for parser {parser_name}: {e}")
        return {"error": str(e)}, 500

@objects_bp.route('/objects/download', methods=['GET'])
def download_objects_il():
    """Download all objects as zip (custom export)."""
    try:
        objects = Object.query.all()
        objects_dict = [obj.as_dict(custom_keys=True) for obj in objects]
        il_content = json.dumps(objects_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"objects.json", il_content)

        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"objects.zip"
        )

    except Exception as e:
        logging.error(f"Error downloading objects: {e}")
        return {"error": str(e)}, 500

@objects_bp.route('/objects', methods=['GET'])
def get_objects():
    """List all object names globally. Returns 200."""
    objects = Object.query.all()
    return jsonify([obj.name for obj in objects]), 200

@objects_bp.route('/objects/<string:name>', methods=['GET'])
def get_object(name):
    """Get full object by name, including fields and dependencies."""
    obj = Object.query.filter_by(name=name).first()
    if obj:
        return jsonify({
            "id": obj.id,
            "name": obj.name,
            "reference": obj.reference,
            "note": obj.note,
            "log_independently": obj.log_independently,
            "log_with_parent": obj.log_with_parent,
            "endianness": obj.endianness,
            "scope": obj.scope,
            "depends_on": [dep.as_dict() for dep in obj.depends_on],
            "fields": [field.as_dict() for field in obj.fields]
        }), 200
    return jsonify({"error": "Object not found"}), 404

@objects_bp.route('/objects', methods=['POST'])
def add_object():
    """Create a global object (unscoped). Returns 201."""
    data = request.get_json()
    name = data.get('name')
    reference = data.get('reference')
    note = data.get('note')
    log_independently = data.get('log_independently', False)
    log_with_parent = data.get('log_with_parent', True)
    endianness = data.get('endianness')
    scope = data.get('scope', 'general')
    new_object = Object(
        name=name,
        reference=reference,
        note=note,
        log_independently=log_independently,
        log_with_parent=log_with_parent,
        endianness=endianness,
        scope=scope
    )
    db.session.add(new_object)
    db.session.commit()
    return jsonify({"message": f"Object '{name}' added successfully.", "id": new_object.id}), 201

@objects_bp.route('/objects/<string:name>', methods=['DELETE'])
def delete_object(name):
    """Delete a global object by name. Returns 204 or 404."""
    obj = Object.query.filter_by(name=name).first()
    if obj:
        db.session.delete(obj)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Object not found"}), 404

@objects_bp.route('/objects/<string:name>', methods=['PUT'])
def update_object(name):
    """Update a global object by name. Returns 200 or 404."""
    data = request.get_json()
    obj = Object.query.filter_by(name=name).first()
    if obj:
        obj.reference = data.get('reference', obj.reference)
        obj.note = data.get('note', obj.note)
        obj.log_independently = data.get('log_independently', obj.log_independently)
        obj.log_with_parent = data.get('log_with_parent', obj.log_with_parent)
        obj.endianness = data.get('endianness', obj.endianness)
        obj.scope = data.get('scope', obj.scope)
        db.session.commit()
        return jsonify({"message": f"Object '{name}' updated successfully."}), 200
    return jsonify({"error": "Object not found"}), 404

@objects_bp.route('/objects/<int:object_id>/fields', methods=['POST'])
def add_object_field(object_id):
    """Add a field to an object by id. Validates payload; returns 201 or 404."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    conditional_fields = data.get('conditional_fields') or []

    new_field = ObjectField(
        object_id=object_id,
        offset=data['offset'],
        name=data['name'],
        description=data.get('description'),
        type=data['type'],
        size=data.get('size'),
        notes=data.get('notes'),
        reference_type=data.get('reference_type'),
        element_type=data.get('element_type'),
        reference_scope=data.get('reference_scope'),
        inputs=data.get('inputs'),
        additional_inputs=data.get('additional_inputs'),
        conditional_fields=conditional_fields,
        until_condition=data.get('until_condition')
    )
    db.session.add(new_field)
    db.session.commit()
    return jsonify({"message": "Object field added successfully.", "id": new_field.id}), 201

@objects_bp.route('/objects/<int:object_id>/fields/bulk', methods=['POST'])
def bulk_add_object_fields(object_id):
    """Bulk add fields to an object in one request. Validates all before insert."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    if not isinstance(data, dict) or 'fields' not in data:
        return jsonify({"error": "Request must contain 'fields' array"}), 400
    
    fields_to_add = data['fields']
    if not isinstance(fields_to_add, list):
        return jsonify({"error": "'fields' must be an array"}), 400
    
    if len(fields_to_add) == 0:
        return jsonify({"error": "No fields provided"}), 400
    
    # Validate all fields first before inserting any
    validation_errors = []
    for i, field_data in enumerate(fields_to_add):
        error_response, error_code = validate_object_field_data(field_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some fields",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field names within the batch
    field_names = [f.get("name") for f in fields_to_add]
    if len(field_names) != len(set(field_names)):
        return jsonify({"error": "Duplicate field names detected in import batch"}), 400
    
    # Check for duplicates with existing fields
    existing_names = {f.name for f in obj.fields}
    duplicates = [name for name in field_names if name in existing_names]
    if duplicates:
        return jsonify({
            "error": "Some field names already exist in this object",
            "duplicates": duplicates
        }), 400
    
    # Check for offset overlaps (warning, not error)
    offsets = [f.get("offset") for f in fields_to_add if f.get("offset") is not None]
    if len(offsets) != len(set(offsets)):
        # Has duplicate offsets - could be intentional for variable-length fields
        pass  # Just log it, don't fail
    
    # All validation passed, insert all fields in a transaction
    try:
        new_fields = []
        for field_data in fields_to_add:
            conditional_fields = field_data.get('conditional_fields') or []
            new_field = ObjectField(
                object_id=object_id,
                offset=field_data['offset'],
                name=field_data['name'],
                description=field_data.get('description'),
                type=field_data['type'],
                size=field_data.get('size'),
                notes=field_data.get('notes'),
                reference_type=field_data.get('reference_type'),
                element_type=field_data.get('element_type'),
                reference_scope=field_data.get('reference_scope'),
                inputs=field_data.get('inputs'),
                additional_inputs=field_data.get('additional_inputs'),
                conditional_fields=conditional_fields,
                until_condition=field_data.get('until_condition')
            )
            db.session.add(new_field)
            new_fields.append(new_field)
        
        db.session.commit()
        return jsonify({
            "message": f"Successfully imported {len(new_fields)} object fields",
            "count": len(new_fields),
            "ids": [f.id for f in new_fields]
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@objects_bp.route('/object-fields/<int:field_id>', methods=['PUT'])
def update_object_field(field_id):
    """Update an object field by id (partial). Returns 200 or 404."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_object_field_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

    # Update fields
    if 'offset' in data:
        field.offset = data['offset']
    if 'name' in data:
        field.name = data['name']
    if 'description' in data:
        field.description = data['description']
    if 'type' in data:
        field.type = data['type']
    if 'size' in data:
        field.size = data['size']
    if 'notes' in data:
        field.notes = data['notes']
    if 'reference_type' in data:
        field.reference_type = data['reference_type']
    if 'element_type' in data:
        field.element_type = data['element_type']
    if 'reference_scope' in data:
        field.reference_scope = data['reference_scope']
    if 'inputs' in data:
        field.inputs = data['inputs']
    if 'additional_inputs' in data:
        field.additional_inputs = data['additional_inputs']
    if 'conditional_fields' in data:
        field.conditional_fields = data['conditional_fields']
    if 'until_condition' in data:
        field.until_condition = data['until_condition']

    db.session.commit()
    return jsonify({"message": "Object field updated successfully."}), 200

@objects_bp.route('/object-fields/<int:field_id>', methods=['DELETE'])
def delete_object_field(field_id):
    """Delete an object field by id. Returns 204 or 404."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    db.session.delete(field)
    db.session.commit()
    return '', 204

@objects_bp.route('/objects/<int:object_id>/dependencies', methods=['POST'])
def add_object_dependency(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_object_dependency_data(data)
    if error_response:
        return jsonify(error_response), error_code

    dep = Dependency(
        object_id=object_id,
        name=data["name"],
        type=data["type"],
        size=data.get("size"),
        reference_type=data.get("reference_type"),
        reference_scope=data.get("reference_scope")
    )
    db.session.add(dep)
    db.session.commit()
    return jsonify({"message": "Object dependency added successfully.", "id": dep.id}), 201

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields', methods=['GET'])
def get_object_fields_scoped(parser_name, object_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    return jsonify([field.as_dict() for field in obj.fields]), 200

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields', methods=['POST'])
def add_object_field_scoped(parser_name, object_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    data = request.get_json()
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    conditional_fields = data.get('conditional_fields') or []

    new_field = ObjectField(
        object_id=object_id,
        offset=data['offset'],
        name=data['name'],
        description=data.get('description'),
        type=data['type'],
        size=data.get('size'),
        notes=data.get('notes'),
        reference_type=data.get('reference_type'),
        element_type=data.get('element_type'),
        reference_scope=data.get('reference_scope'),
        inputs=data.get('inputs'),
        additional_inputs=data.get('additional_inputs'),
        conditional_fields=conditional_fields,
        until_condition=data.get('until_condition')
    )
    db.session.add(new_field)
    db.session.commit()
    return jsonify({"message": "Object field added successfully.", "id": new_field.id}), 201

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields/bulk', methods=['POST'])
def bulk_add_object_fields_scoped(parser_name, object_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    data = request.get_json()
    if not isinstance(data, dict) or 'fields' not in data:
        return jsonify({"error": "Request must contain 'fields' array"}), 400
    
    fields_to_add = data['fields']
    if not isinstance(fields_to_add, list):
        return jsonify({"error": "'fields' must be an array"}), 400
    
    if len(fields_to_add) == 0:
        return jsonify({"error": "No fields provided"}), 400
    
    # Validate all fields first before inserting any
    validation_errors = []
    for i, field_data in enumerate(fields_to_add):
        error_response, error_code = validate_object_field_data(field_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some fields",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field names within the batch
    field_names = [f.get("name") for f in fields_to_add]
    if len(field_names) != len(set(field_names)):
        return jsonify({"error": "Duplicate field names detected in import batch"}), 400
    
    # Check for duplicates with existing fields
    existing_names = {f.name for f in obj.fields}
    duplicates = [name for name in field_names if name in existing_names]
    if duplicates:
        return jsonify({
            "error": "Some field names already exist in this object",
            "duplicates": duplicates
        }), 400
    
    # All validation passed, insert all fields in a transaction
    try:
        new_fields = []
        for field_data in fields_to_add:
            conditional_fields = field_data.get('conditional_fields') or []
            new_field = ObjectField(
                object_id=object_id,
                offset=field_data['offset'],
                name=field_data['name'],
                description=field_data.get('description'),
                type=field_data['type'],
                size=field_data.get('size'),
                notes=field_data.get('notes'),
                reference_type=field_data.get('reference_type'),
                element_type=field_data.get('element_type'),
                reference_scope=field_data.get('reference_scope'),
                inputs=field_data.get('inputs'),
                additional_inputs=field_data.get('additional_inputs'),
                conditional_fields=conditional_fields,
                until_condition=field_data.get('until_condition')
            )
            db.session.add(new_field)
            new_fields.append(new_field)
        
        db.session.commit()
        return jsonify({
            "message": f"Successfully imported {len(new_fields)} object fields",
            "count": len(new_fields),
            "ids": [f.id for f in new_fields]
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields/<int:field_id>', methods=['GET'])
def get_object_field_scoped(parser_name, object_id, field_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404
    
    # Verify field belongs to this object
    if field.object_id != object_id:
        return jsonify({"error": "Field does not belong to this object"}), 403
    
    return jsonify(field.as_dict()), 200

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields/<int:field_id>', methods=['PUT'])
def update_object_field_scoped(parser_name, object_id, field_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404
    
    # Verify field belongs to this object
    if field.object_id != object_id:
        return jsonify({"error": "Field does not belong to this object"}), 403
    
    data = request.get_json()
    error_response, error_code = validate_object_field_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

    # Update fields
    if 'offset' in data:
        field.offset = data['offset']
    if 'name' in data:
        field.name = data['name']
    if 'description' in data:
        field.description = data['description']
    if 'type' in data:
        field.type = data['type']
    if 'size' in data:
        field.size = data['size']
    if 'notes' in data:
        field.notes = data['notes']
    if 'reference_type' in data:
        field.reference_type = data['reference_type']
    if 'element_type' in data:
        field.element_type = data['element_type']
    if 'reference_scope' in data:
        field.reference_scope = data['reference_scope']
    if 'inputs' in data:
        field.inputs = data['inputs']
    if 'additional_inputs' in data:
        field.additional_inputs = data['additional_inputs']
    if 'conditional_fields' in data:
        field.conditional_fields = data['conditional_fields']
    if 'until_condition' in data:
        field.until_condition = data['until_condition']

    db.session.commit()
    return jsonify({"message": "Object field updated successfully."}), 200

@objects_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/fields/<int:field_id>', methods=['DELETE'])
def delete_object_field_scoped(parser_name, object_id, field_id):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404
    
    # Verify field belongs to this object
    if field.object_id != object_id:
        return jsonify({"error": "Field does not belong to this object"}), 403
    
    db.session.delete(field)
    db.session.commit()
    return '', 204
