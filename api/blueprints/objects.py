from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Object, ObjectField, Dependency, Configuration, Parser, Input
from serializers import (
    object_docx_dict,
    object_field_docx_dict,
    input_docx_dict,
    impacted_parsers_for_configuration_id,
)
from validators import validate_object_field_data, validate_object_dependency_data

objects_bp = Blueprint('objects', __name__)


def _get_parser(parser_name: str):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _normalize_object_payload(data: dict) -> dict:
    mapping = {
        "object_name": "name",
        "object_reference": "reference",
        "object_note": "note",
        "object_endianness": "endianness",
    }
    for src, dest in mapping.items():
        if src in data and dest not in data:
            data[dest] = data.get(src)
    return data


def _normalize_object_field_payload(data: dict) -> dict:
    mapping = {
        "object_field_offset": "offset",
        "object_offset": "offset",
        "object_field_name": "name",
        "object_name": "name",
        "object_field_description": "description",
        "object_description": "description",
        "object_field_type": "type",
        "object_type": "type",
        "object_field_size": "size",
        "object_size": "size",
        "object_field_notes": "notes",
        "object_notes": "notes",
        "object_field_reference_type": "reference_type",
        "object_reference_type": "reference_type",
        "object_field_element_type": "element_type",
        "object_element_type": "element_type",
        "object_field_reference_scope": "reference_scope",
        "object_reference_scope": "reference_scope",
        "object_field_endianness": "endianness",
        "object_endianness": "endianness",
    }
    for src, dest in mapping.items():
        if src in data and dest not in data:
            data[dest] = data.get(src)
    return data


def _validate_input_payload(data: dict):
    if "source" not in data:
        return {"error": "source is required"}, 400
    if "is_additional" not in data:
        return {"error": "is_additional is required"}, 400
    if not isinstance(data.get("source"), str):
        return {"error": "source must be a string"}, 400
    if not isinstance(data.get("is_additional"), bool):
        return {"error": "is_additional must be a boolean"}, 400
    return None, None


def _apply_object_fields(obj: Object, field_ids):
    if field_ids is None:
        return None
    if not isinstance(field_ids, list):
        return jsonify({"error": "object_fields must be a list"}), 400

    fields = ObjectField.query.filter(ObjectField.id.in_(field_ids)).all() if field_ids else []
    if len(fields) != len(field_ids):
        return jsonify({"error": "One or more object_fields not found"}), 404

    if field_ids:
        ObjectField.query.filter(
            ObjectField.object_id == obj.id,
            ~ObjectField.id.in_(field_ids),
        ).update({"object_id": None}, synchronize_session=False)
    else:
        ObjectField.query.filter(ObjectField.object_id == obj.id).update(
            {"object_id": None}, synchronize_session=False
        )

    for field in fields:
        field.object_id = obj.id

    return None


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['GET'])
def list_objects_for_parser_docx(parser_name):
    """List objects associated with a parser configuration."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        objects = []
    else:
        objects = Object.query.filter_by(configuration_id=parser.configuration_id).all()

    return jsonify({
        "number_of_objects": len(objects),
        "objects": [object_docx_dict(obj) for obj in objects],
    }), 200


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['POST'])
def add_object_to_parser_docx(parser_name):
    """Create an object and associate it with the parser configuration."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = _normalize_object_payload(request.get_json() or {})
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "object_name is required"}), 400

    obj = Object(
        configuration_id=parser.configuration_id,
        name=name,
        reference=data.get("reference"),
        note=data.get("note"),
        log_independently=data.get("log_independently", False),
        log_with_parent=data.get("log_with_parent", True),
        endianness=data.get("endianness"),
        scope=data.get("scope", "general"),
    )
    db.session.add(obj)
    db.session.flush()

    apply_error = _apply_object_fields(obj, data.get("object_fields"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"object_id": obj.id}), 201


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['PUT'])
def associate_object_to_parser_docx(parser_name):
    """Associate an existing object with the parser configuration."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = request.get_json() or {}
    object_id = data.get("object_id")
    if object_id is None:
        return jsonify({"error": "object_id is required"}), 400

    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    obj.configuration_id = parser.configuration_id
    db.session.commit()
    return '', 204


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['DELETE'])
def disassociate_object_from_parser_docx(parser_name):
    """Disassociate an object from the parser configuration."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 400

    data = request.get_json() or {}
    object_id = data.get("object_id")
    if object_id is None:
        return jsonify({"error": "object_id is required"}), 400

    obj = Object.query.get(object_id)
    if not obj or obj.configuration_id != parser.configuration_id:
        return jsonify({"error": "Object does not belong to this parser"}), 404

    obj.configuration_id = None
    db.session.commit()
    return '', 204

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
    
    data = _normalize_object_payload(request.get_json() or {})
    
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
    """List all objects globally (docx shape)."""
    objects = Object.query.all()
    return jsonify({
        "number_of_objects": len(objects),
        "objects": [object_docx_dict(obj) for obj in objects],
    }), 200


@objects_bp.route('/objects', methods=['POST'])
def add_object():
    """Create a global object (unscoped). Returns docx response."""
    data = _normalize_object_payload(request.get_json() or {})
    name = data.get('name')
    if not name or not isinstance(name, str):
        return jsonify({"error": "object_name is required"}), 400

    new_object = Object(
        name=name,
        reference=data.get('reference'),
        note=data.get('note'),
        log_independently=data.get('log_independently', False),
        log_with_parent=data.get('log_with_parent', True),
        endianness=data.get('endianness'),
        scope=data.get('scope', 'general'),
        configuration_id=data.get('configuration_id'),
    )
    db.session.add(new_object)
    db.session.flush()

    apply_error = _apply_object_fields(new_object, data.get("object_fields"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"object_id": new_object.id}), 201


@objects_bp.route('/objects/<int:object_id>', methods=['GET'])
def get_object(object_id):
    """Get object by id (docx shape)."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    return jsonify(object_docx_dict(obj, include_id=False)), 200


@objects_bp.route('/objects/<int:object_id>', methods=['PUT'])
def update_object(object_id):
    """Update a global object by id. Returns 204."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = _normalize_object_payload(request.get_json() or {})
    if 'name' in data:
        obj.name = data.get('name')
    if 'reference' in data:
        obj.reference = data.get('reference')
    if 'note' in data:
        obj.note = data.get('note')
    if 'log_independently' in data:
        obj.log_independently = data.get('log_independently')
    if 'log_with_parent' in data:
        obj.log_with_parent = data.get('log_with_parent')
    if 'endianness' in data:
        obj.endianness = data.get('endianness')
    if 'scope' in data:
        obj.scope = data.get('scope')

    apply_error = _apply_object_fields(obj, data.get("object_fields"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return '', 204


@objects_bp.route('/objects/<int:object_id>', methods=['DELETE'])
def delete_object(object_id):
    """Delete a global object by id. Returns impacted parsers."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    impacted = impacted_parsers_for_configuration_id(obj.configuration_id)
    db.session.delete(obj)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200

@objects_bp.route('/objects/<int:object_id>/fields', methods=['GET'])
def list_object_fields(object_id):
    """List fields for a specific object (docx shape)."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    fields = ObjectField.query.filter_by(object_id=object_id).all()
    return jsonify({
        "number_of_fields": len(fields),
        "fields": [object_field_docx_dict(field) for field in fields],
    }), 200


@objects_bp.route('/objects/<int:object_id>/fields', methods=['POST'])
def add_object_field(object_id):
    """Add a field to an object by id. Returns docx response."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = _normalize_object_field_payload(request.get_json() or {})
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
        endianness=data.get('endianness'),
        inputs=data.get('inputs'),
        additional_inputs=data.get('additional_inputs'),
        conditional_fields=conditional_fields,
        until_condition=data.get('until_condition')
    )
    db.session.add(new_field)
    db.session.commit()
    return jsonify({"object_field_id": new_field.id}), 201


@objects_bp.route('/objects/<int:object_id>/fields', methods=['PUT'])
def associate_object_field(object_id):
    """Associate an existing object field with an object."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("object_field_id")
    if field_id is None:
        return jsonify({"error": "object_field_id is required"}), 400

    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    field.object_id = object_id
    db.session.commit()
    return '', 204


@objects_bp.route('/objects/<int:object_id>/fields', methods=['DELETE'])
def disassociate_object_field(object_id):
    """Disassociate an object field from an object."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("object_field_id")
    if field_id is None:
        return jsonify({"error": "object_field_id is required"}), 400

    field = ObjectField.query.get(field_id)
    if not field or field.object_id != object_id:
        return jsonify({"error": "Object field not associated with object"}), 404

    field.object_id = None
    db.session.commit()
    return '', 204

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
    normalized_fields = []
    for i, field_data in enumerate(fields_to_add):
        field_data = _normalize_object_field_payload(field_data)
        normalized_fields.append(field_data)
        error_response, error_code = validate_object_field_data(field_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some fields",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field names within the batch
    field_names = [f.get("name") for f in normalized_fields]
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
    offsets = [f.get("offset") for f in normalized_fields if f.get("offset") is not None]
    if len(offsets) != len(set(offsets)):
        # Has duplicate offsets - could be intentional for variable-length fields
        pass  # Just log it, don't fail
    
    # All validation passed, insert all fields in a transaction
    try:
        new_fields = []
        for field_data in normalized_fields:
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
                endianness=field_data.get('endianness'),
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

@objects_bp.route('/object_fields', methods=['GET'])
def list_object_fields_global():
    """List all object fields (docx shape)."""
    fields = ObjectField.query.all()
    return jsonify({
        "number_of_fields": len(fields),
        "fields": [object_field_docx_dict(field) for field in fields],
    }), 200


@objects_bp.route('/object_fields', methods=['POST'])
def create_object_field_global():
    """Create an object field with no association."""
    data = _normalize_object_field_payload(request.get_json() or {})
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    conditional_fields = data.get('conditional_fields') or []
    field = ObjectField(
        object_id=data.get('object_id'),
        offset=data['offset'],
        name=data['name'],
        description=data.get('description'),
        type=data['type'],
        size=data.get('size'),
        notes=data.get('notes'),
        reference_type=data.get('reference_type'),
        element_type=data.get('element_type'),
        reference_scope=data.get('reference_scope'),
        endianness=data.get('endianness'),
        inputs=data.get('inputs'),
        additional_inputs=data.get('additional_inputs'),
        conditional_fields=conditional_fields,
        until_condition=data.get('until_condition')
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"object_field_id": field.id}), 201


@objects_bp.route('/object_fields/<int:field_id>', methods=['GET'])
def get_object_field(field_id):
    """Get an object field by id (docx shape)."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404
    return jsonify(object_field_docx_dict(field, include_id=False)), 200


@objects_bp.route('/object_fields/<int:field_id>', methods=['PUT'])
def update_object_field(field_id):
    """Update an object field by id. Returns 204 or 404."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = _normalize_object_field_payload(request.get_json() or {})
    error_response, error_code = validate_object_field_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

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
    if 'endianness' in data:
        field.endianness = data['endianness']
    if 'inputs' in data:
        field.inputs = data['inputs']
    if 'additional_inputs' in data:
        field.additional_inputs = data['additional_inputs']
    if 'conditional_fields' in data:
        field.conditional_fields = data['conditional_fields']
    if 'until_condition' in data:
        field.until_condition = data['until_condition']

    db.session.commit()
    return '', 204


@objects_bp.route('/object_fields/<int:field_id>', methods=['DELETE'])
def delete_object_field(field_id):
    """Delete an object field by id. Returns impacted objects."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    impacted = []
    if field.object_id is not None:
        impacted = [field.object_id]

    db.session.delete(field)
    db.session.commit()
    return jsonify({"impacted_objects": impacted}), 200


@objects_bp.route('/object_fields/<int:field_id>/inputs', methods=['GET'])
def list_inputs_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    inputs = Input.query.filter_by(object_field_id=field_id).all()
    return jsonify({
        "number_of_inputs": len(inputs),
        "inputs": [input_docx_dict(item) for item in inputs],
    }), 200


@objects_bp.route('/object_fields/<int:field_id>/inputs', methods=['POST'])
def add_input_to_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = _validate_input_payload(data)
    if error_response:
        return jsonify(error_response), error_code

    new_input = Input(
        source=data.get("source"),
        is_additional=data.get("is_additional"),
        object_field_id=field_id,
    )
    db.session.add(new_input)
    db.session.commit()
    return jsonify({"input_id": new_input.id}), 201


@objects_bp.route('/object_fields/<int:field_id>/inputs', methods=['PUT'])
def associate_input_to_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    input_id = data.get("input_id")
    if input_id is None:
        return jsonify({"error": "input_id is required"}), 400

    inp = Input.query.get(input_id)
    if not inp:
        return jsonify({"error": "Input not found"}), 404

    inp.object_field_id = field_id
    db.session.commit()
    return '', 204


@objects_bp.route('/object_fields/<int:field_id>/inputs', methods=['DELETE'])
def disassociate_input_from_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    input_id = data.get("input_id")
    if input_id is None:
        return jsonify({"error": "input_id is required"}), 400

    inp = Input.query.get(input_id)
    if not inp or inp.object_field_id != field_id:
        return jsonify({"error": "Input not associated with object field"}), 404

    inp.object_field_id = None
    db.session.commit()
    return '', 204


@objects_bp.route('/inputs', methods=['GET'])
def list_inputs():
    inputs = Input.query.all()
    return jsonify({
        "number_of_inputs": len(inputs),
        "inputs": [input_docx_dict(item) for item in inputs],
    }), 200


@objects_bp.route('/inputs', methods=['POST'])
def create_input():
    data = request.get_json() or {}
    error_response, error_code = _validate_input_payload(data)
    if error_response:
        return jsonify(error_response), error_code

    object_field_id = data.get("object_field_id")
    if object_field_id is not None:
        field = ObjectField.query.get(object_field_id)
        if not field:
            return jsonify({"error": "Object field not found"}), 404

    new_input = Input(
        source=data.get("source"),
        is_additional=data.get("is_additional"),
        object_field_id=object_field_id,
    )
    db.session.add(new_input)
    db.session.commit()
    return jsonify({"input_id": new_input.id}), 201


@objects_bp.route('/inputs/<int:input_id>', methods=['GET'])
def get_input(input_id):
    inp = Input.query.get(input_id)
    if not inp:
        return jsonify({"error": "Input not found"}), 404
    return jsonify(input_docx_dict(inp)), 200


@objects_bp.route('/inputs/<int:input_id>', methods=['PUT'])
def update_input(input_id):
    inp = Input.query.get(input_id)
    if not inp:
        return jsonify({"error": "Input not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = _validate_input_payload(data)
    if error_response:
        return jsonify(error_response), error_code

    inp.source = data.get("source")
    inp.is_additional = data.get("is_additional")
    db.session.commit()
    return '', 204


@objects_bp.route('/inputs/<int:input_id>', methods=['DELETE'])
def delete_input(input_id):
    inp = Input.query.get(input_id)
    if not inp:
        return jsonify({"error": "Input not found"}), 404

    impacted = []
    if inp.object_field_id is not None:
        impacted = [inp.object_field_id]

    db.session.delete(inp)
    db.session.commit()
    return jsonify({"impacted_object_fields": impacted}), 200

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
    
    data = _normalize_object_field_payload(request.get_json() or {})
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
        endianness=data.get('endianness'),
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
    normalized_fields = []
    for i, field_data in enumerate(fields_to_add):
        field_data = _normalize_object_field_payload(field_data)
        normalized_fields.append(field_data)
        error_response, error_code = validate_object_field_data(field_data)
        if error_response:
            validation_errors.append({"index": i, "error": error_response})
    
    if validation_errors:
        return jsonify({
            "error": "Validation failed for some fields",
            "details": validation_errors
        }), 400
    
    # Check for duplicate field names within the batch
    field_names = [f.get("name") for f in normalized_fields]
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
        for field_data in normalized_fields:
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
                endianness=field_data.get('endianness'),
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
    
    data = _normalize_object_field_payload(request.get_json() or {})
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
    if 'endianness' in data:
        field.endianness = data['endianness']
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
