from flask import Blueprint, jsonify, request

from models import (
    db,
    Object,
    ObjectField,
    Parser,
    Input,
    ConditionalField,
    ConditionalTuple,
    UntilConditional,
    Dependency,
)
from scope_utils import resolve_scope_id
from serializers import (
    object_docx_dict,
    object_field_docx_dict,
    object_field_detail_docx_dict,
    input_docx_dict,
    conditional_field_docx_dict,
    conditional_tuple_docx_dict,
    until_conditional_docx_dict,
    impacted_parsers_for_parser_id,
)
from validators import (
    validate_object_field_data,
    validate_until_conditional_data,
    validate_conditional_field_data,
    validate_conditional_tuple_data,
    validate_optional_scope_id,
)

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
    }
    for src, dest in mapping.items():
        if src in data and dest not in data:
            data[dest] = data.get(src)
    return data


def _normalize_object_field_payload(data: dict) -> dict:
    mapping = {
        "object_field_offset": "offset",
        "object_field_name": "name",
        "object_field_description": "description",
        "object_field_type": "type",
        "object_field_size": "size",
        "object_field_notes": "notes",
        "object_field_reference_type": "reference_type",
        "object_field_element_type": "element_type",
        "object_field_reference_scope": "reference_scope",
        "object_field_endianness": "endianness",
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


def _extract_list_field(data: dict, keys):
    for key in keys:
        if key in data:
            return data.get(key)
    return None


def _apply_field_inputs(field: ObjectField, input_ids):
    if input_ids is None:
        return None
    if not isinstance(input_ids, list):
        return jsonify({"error": "inputs must be a list"}), 400

    inputs = Input.query.filter(Input.id.in_(input_ids)).all() if input_ids else []
    if len(inputs) != len(input_ids):
        return jsonify({"error": "One or more inputs not found"}), 404

    if input_ids:
        Input.query.filter(
            Input.object_field_id == field.id,
            ~Input.id.in_(input_ids),
        ).update({"object_field_id": None}, synchronize_session=False)
    else:
        Input.query.filter(Input.object_field_id == field.id).update(
            {"object_field_id": None}, synchronize_session=False
        )

    for inp in inputs:
        inp.object_field_id = field.id

    return None


def _apply_field_conditionals(field: ObjectField, conditional_ids):
    if conditional_ids is None:
        return None
    if not isinstance(conditional_ids, list):
        return jsonify({"error": "conditional_field_ids must be a list"}), 400

    conditionals = (
        ConditionalField.query.filter(ConditionalField.id.in_(conditional_ids)).all()
        if conditional_ids
        else []
    )
    if len(conditionals) != len(conditional_ids):
        return jsonify({"error": "One or more conditional_fields not found"}), 404

    if conditional_ids:
        ConditionalField.query.filter(
            ConditionalField.object_field_id == field.id,
            ~ConditionalField.id.in_(conditional_ids),
        ).update({"object_field_id": None}, synchronize_session=False)
    else:
        ConditionalField.query.filter(ConditionalField.object_field_id == field.id).update(
            {"object_field_id": None}, synchronize_session=False
        )

    for cond in conditionals:
        cond.object_field_id = field.id

    return None


def _apply_field_until_conditionals(field: ObjectField, until_ids):
    if until_ids is None:
        return None
    if not isinstance(until_ids, list):
        return jsonify({"error": "until_conditional_ids must be a list"}), 400

    until_conditionals = (
        UntilConditional.query.filter(UntilConditional.id.in_(until_ids)).all()
        if until_ids
        else []
    )
    if len(until_conditionals) != len(until_ids):
        return jsonify({"error": "One or more until_conditionals not found"}), 404

    if until_ids:
        UntilConditional.query.filter(
            UntilConditional.object_field_id == field.id,
            ~UntilConditional.id.in_(until_ids),
        ).update({"object_field_id": None}, synchronize_session=False)
    else:
        UntilConditional.query.filter(UntilConditional.object_field_id == field.id).update(
            {"object_field_id": None}, synchronize_session=False
        )

    for entry in until_conditionals:
        entry.object_field_id = field.id

    return None


def _apply_conditional_tuples(conditional_field: ConditionalField, tuple_ids):
    if tuple_ids is None:
        return None
    if not isinstance(tuple_ids, list):
        return jsonify({"error": "conditional_tuple_ids must be a list"}), 400

    tuples = (
        ConditionalTuple.query.filter(ConditionalTuple.id.in_(tuple_ids)).all()
        if tuple_ids
        else []
    )
    if len(tuples) != len(tuple_ids):
        return jsonify({"error": "One or more conditional_tuple_ids not found"}), 404

    if tuple_ids:
        ConditionalTuple.query.filter(
            ConditionalTuple.conditional_field_id == conditional_field.id,
            ~ConditionalTuple.id.in_(tuple_ids),
        ).update({"conditional_field_id": None}, synchronize_session=False)
    else:
        ConditionalTuple.query.filter(
            ConditionalTuple.conditional_field_id == conditional_field.id
        ).update({"conditional_field_id": None}, synchronize_session=False)

    for entry in tuples:
        entry.conditional_field_id = conditional_field.id

    return None


def _apply_object_fields(obj: Object, field_ids):
    if field_ids is None:
        return None
    if not isinstance(field_ids, list):
        return jsonify({"error": "object_field_ids must be a list"}), 400

    fields = ObjectField.query.filter(ObjectField.id.in_(field_ids)).all() if field_ids else []
    if len(fields) != len(field_ids):
        return jsonify({"error": "One or more object_field_ids not found"}), 404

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


def _apply_object_dependencies(obj: Object, dependency_ids):
    if dependency_ids is None:
        return None
    if obj.id is None:
        return jsonify({"error": "Object is required to associate dependencies"}), 400
    if not isinstance(dependency_ids, list):
        return jsonify({"error": "dependency_ids must be a list"}), 400

    deps = Dependency.query.filter(Dependency.id.in_(dependency_ids)).all() if dependency_ids else []
    if len(deps) != len(dependency_ids):
        return jsonify({"error": "One or more dependencies not found"}), 404

    if dependency_ids:
        Dependency.query.filter(
            Dependency.object_id == obj.id,
            ~Dependency.id.in_(dependency_ids),
        ).update({"object_id": None}, synchronize_session=False)
    else:
        Dependency.query.filter(Dependency.object_id == obj.id).update(
            {"object_id": None}, synchronize_session=False
        )

    for dep in deps:
        dep.object_id = obj.id

    return None


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['GET'])
def list_objects_for_parser_docx(parser_name):
    """List objects associated with a parser."""
    parser, error = _get_parser(parser_name)
    if error:
        return error
    objects = Object.query.filter_by(parser_id=parser.id).all()

    return jsonify({
        "num_objects": len(objects),
        "objects": [object_docx_dict(obj) for obj in objects],
    }), 200


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['POST'])
def add_object_to_parser_docx(parser_name):
    """Create an object and associate it with the parser."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = _normalize_object_payload(request.get_json() or {})
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "object_name is required"}), 400

    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return jsonify(scope_error), scope_code

    scope_id, scope_resolution_error = resolve_scope_id(data.get("scope_id"), parser=parser)
    if scope_resolution_error:
        return scope_resolution_error

    obj = Object(
        parser_id=parser.id,
        scope_id=scope_id,
        name=name,
        reference=data.get("reference"),
        note=data.get("note"),
        log_independently=data.get("log_independently", False),
        log_with_parent=data.get("log_with_parent", True),
        endianness=data.get("endianness"),
    )
    db.session.add(obj)
    db.session.flush()

    apply_error = _apply_object_fields(obj, data.get("object_field_ids"))
    if apply_error:
        db.session.rollback()
        return apply_error

    dependency_ids = data.get("dependency_ids")
    if dependency_ids is not None:
        apply_error = _apply_object_dependencies(obj, dependency_ids)
        if apply_error:
            db.session.rollback()
            return apply_error

    db.session.commit()
    return jsonify({"object_id": obj.id}), 201


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['PUT'])
def associate_object_to_parser_docx(parser_name):
    """Associate an existing object with the parser."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    object_id = data.get("object_id")
    if object_id is None:
        return jsonify({"error": "object_id is required"}), 400

    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    obj.parser_id = parser.id
    db.session.commit()
    return '', 204


@objects_bp.route('/parsers/<string:parser_name>/objects', methods=['DELETE'])
def disassociate_object_from_parser_docx(parser_name):
    """Disassociate an object from the parser."""
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    object_id = data.get("object_id")
    if object_id is None:
        return jsonify({"error": "object_id is required"}), 400

    obj = Object.query.get(object_id)
    if not obj or obj.parser_id != parser.id:
        return jsonify({"error": "Object does not belong to this parser"}), 404

    obj.parser_id = None
    db.session.commit()
    return '', 204


@objects_bp.route('/objects', methods=['GET'])
def get_objects():
    """List all objects globally (docx shape)."""
    objects = Object.query.all()
    return jsonify({
        "num_objects": len(objects),
        "objects": [object_docx_dict(obj) for obj in objects],
    }), 200


@objects_bp.route('/objects', methods=['POST'])
def add_object():
    """Create a global object (unscoped). Returns docx response."""
    data = _normalize_object_payload(request.get_json() or {})
    name = data.get('name')
    if not name or not isinstance(name, str):
        return jsonify({"error": "object_name is required"}), 400

    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return jsonify(scope_error), scope_code

    scope_id, scope_resolution_error = resolve_scope_id(data.get("scope_id"))
    if scope_resolution_error:
        return scope_resolution_error

    new_object = Object(
        scope_id=scope_id,
        name=name,
        reference=data.get('reference'),
        note=data.get('note'),
        log_independently=data.get('log_independently', False),
        log_with_parent=data.get('log_with_parent', True),
    )
    db.session.add(new_object)
    db.session.flush()

    apply_error = _apply_object_fields(new_object, data.get("object_field_ids"))
    if apply_error:
        db.session.rollback()
        return apply_error

    dependency_ids = data.get("dependency_ids")
    if dependency_ids is not None:
        apply_error = _apply_object_dependencies(new_object, dependency_ids)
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
    return jsonify(object_docx_dict(obj, include_id=True)), 200


@objects_bp.route('/objects/<int:object_id>', methods=['PUT'])
def update_object(object_id):
    """Update a global object by id. Returns 204."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = _normalize_object_payload(request.get_json() or {})
    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return jsonify(scope_error), scope_code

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
    if 'scope_id' in data:
        scope_id, scope_resolution_error = resolve_scope_id(data.get('scope_id'), parser=obj.parser)
        if scope_resolution_error:
            return scope_resolution_error
        obj.scope_id = scope_id

    apply_error = _apply_object_fields(obj, data.get("object_field_ids"))
    if apply_error:
        db.session.rollback()
        return apply_error

    dependency_ids = data.get("dependency_ids")
    if dependency_ids is not None:
        apply_error = _apply_object_dependencies(obj, dependency_ids)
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

    impacted = impacted_parsers_for_parser_id(obj.parser_id)
    db.session.delete(obj)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted}), 200

@objects_bp.route('/objects/<int:object_id>/object_fields', methods=['GET'])
def list_object_fields(object_id):
    """List fields for a specific object (docx shape)."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    fields = ObjectField.query.filter_by(object_id=object_id).all()
    return jsonify({
        "num_object_fields": len(fields),
        "object_fields": [object_field_docx_dict(field) for field in fields],
    }), 200


@objects_bp.route('/objects/<int:object_id>/object_fields', methods=['POST'])
def add_object_field(object_id):
    """Add a field to an object by id. Returns docx response."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = _normalize_object_field_payload(request.get_json() or {})
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    input_ids = _extract_list_field(data, ["input_ids"])
    conditional_ids = _extract_list_field(data, ["conditional_field_ids"])
    until_ids = _extract_list_field(data, ["until_conditional_ids"])
    dependency_ids = data.get("dependency_ids")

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
    )
    db.session.add(new_field)
    db.session.flush()

    apply_error = _apply_field_inputs(new_field, input_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_conditionals(new_field, conditional_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_until_conditionals(new_field, until_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    if dependency_ids is not None:
        apply_error = _apply_object_dependencies(obj, dependency_ids)
        if apply_error:
            db.session.rollback()
            return apply_error

    db.session.commit()
    return jsonify({"object_field_id": new_field.id}), 201


@objects_bp.route('/objects/<int:object_id>/object_fields', methods=['PUT'])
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


@objects_bp.route('/objects/<int:object_id>/object_fields', methods=['DELETE'])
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

@objects_bp.route('/object_fields', methods=['GET'])
def list_object_fields_global():
    """List all object fields (docx shape)."""
    fields = ObjectField.query.all()
    return jsonify({
        "num_object_fields": len(fields),
        "object_fields": [object_field_docx_dict(field) for field in fields],
    }), 200


@objects_bp.route('/object_fields', methods=['POST'])
def create_object_field_global():
    """Create an object field with no association."""
    data = _normalize_object_field_payload(request.get_json() or {})
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    input_ids = _extract_list_field(data, ["input_ids"])
    conditional_ids = _extract_list_field(data, ["conditional_field_ids"])
    until_ids = _extract_list_field(data, ["until_conditional_ids"])
    dependency_ids = data.get("dependency_ids")

    field = ObjectField(
        object_id=None,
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
    )
    db.session.add(field)
    db.session.flush()

    apply_error = _apply_field_inputs(field, input_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_conditionals(field, conditional_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_until_conditionals(field, until_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    if dependency_ids is not None and field.object_id is not None:
        apply_error = _apply_object_dependencies(field.object, dependency_ids)
        if apply_error:
            db.session.rollback()
            return apply_error

    db.session.commit()
    return jsonify({"object_field_id": field.id}), 201


@objects_bp.route('/object_fields/<int:field_id>', methods=['GET'])
def get_object_field(field_id):
    """Get an object field by id (docx shape)."""
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404
    return jsonify(object_field_detail_docx_dict(field)), 200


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

    input_ids = _extract_list_field(data, ["input_ids"])
    conditional_ids = _extract_list_field(data, ["conditional_field_ids"])
    until_ids = _extract_list_field(data, ["until_conditional_ids"])
    dependency_ids = data.get("dependency_ids")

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

    apply_error = _apply_field_inputs(field, input_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_conditionals(field, conditional_ids)
    if apply_error:
        db.session.rollback()
        return apply_error
    apply_error = _apply_field_until_conditionals(field, until_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    if dependency_ids is not None and field.object_id is not None:
        apply_error = _apply_object_dependencies(field.object, dependency_ids)
        if apply_error:
            db.session.rollback()
            return apply_error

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
    return jsonify({"impacted_object_ids": impacted}), 200


@objects_bp.route('/object_fields/<int:field_id>/inputs', methods=['GET'])
def list_inputs_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    inputs = Input.query.filter_by(object_field_id=field_id).all()
    return jsonify({
        "num_inputs": len(inputs),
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
        "num_inputs": len(inputs),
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
    return jsonify({"impacted_object_field_ids": impacted}), 200


@objects_bp.route('/object_fields/<int:field_id>/until_conditionals', methods=['GET'])
def list_until_conditionals_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    entries = UntilConditional.query.filter_by(object_field_id=field_id).all()
    return jsonify({
        "num_until_conditionals": len(entries),
        "until_conditionals": [until_conditional_docx_dict(entry) for entry in entries],
    }), 200


@objects_bp.route('/object_fields/<int:field_id>/until_conditionals', methods=['POST'])
def add_until_conditional_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_until_conditional_data(data)
    if error_response:
        return jsonify(error_response), error_code

    entry = UntilConditional(
        condition_type=data.get("condition_type"),
        indicator=data.get("indicator"),
        minus=data.get("minus"),
        object_field_id=field_id,
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"until_conditional_id": entry.id}), 201


@objects_bp.route('/object_fields/<int:field_id>/until_conditionals', methods=['PUT'])
def associate_until_conditional_to_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    until_id = data.get("until_conditional_id")
    if until_id is None:
        return jsonify({"error": "until_conditional_id is required"}), 400

    entry = UntilConditional.query.get(until_id)
    if not entry:
        return jsonify({"error": "Until conditional not found"}), 404

    entry.object_field_id = field_id
    db.session.commit()
    return '', 204


@objects_bp.route('/object_fields/<int:field_id>/until_conditionals', methods=['DELETE'])
def disassociate_until_conditional_from_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    until_id = data.get("until_conditional_id")
    if until_id is None:
        return jsonify({"error": "until_conditional_id is required"}), 400

    entry = UntilConditional.query.get(until_id)
    if not entry or entry.object_field_id != field_id:
        return jsonify({"error": "Until conditional not associated with object field"}), 404

    entry.object_field_id = None
    db.session.commit()
    return '', 204


@objects_bp.route('/until_conditionals', methods=['GET'])
def list_until_conditionals():
    entries = UntilConditional.query.all()
    return jsonify({
        "num_until_conditionals": len(entries),
        "until_conditionals": [until_conditional_docx_dict(entry) for entry in entries],
    }), 200


@objects_bp.route('/until_conditionals', methods=['POST'])
def create_until_conditional():
    data = request.get_json() or {}
    error_response, error_code = validate_until_conditional_data(data)
    if error_response:
        return jsonify(error_response), error_code

    object_field_id = data.get("object_field_id")
    if object_field_id is not None:
        field = ObjectField.query.get(object_field_id)
        if not field:
            return jsonify({"error": "Object field not found"}), 404

    entry = UntilConditional(
        condition_type=data.get("condition_type"),
        indicator=data.get("indicator"),
        minus=data.get("minus"),
        object_field_id=object_field_id,
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"until_conditional_id": entry.id}), 201


@objects_bp.route('/until_conditionals/<int:until_id>', methods=['GET'])
def get_until_conditional(until_id):
    entry = UntilConditional.query.get(until_id)
    if not entry:
        return jsonify({"error": "Until conditional not found"}), 404
    return jsonify(until_conditional_docx_dict(entry)), 200


@objects_bp.route('/until_conditionals/<int:until_id>', methods=['PUT'])
def update_until_conditional(until_id):
    entry = UntilConditional.query.get(until_id)
    if not entry:
        return jsonify({"error": "Until conditional not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_until_conditional_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

    if "condition_type" in data:
        entry.condition_type = data.get("condition_type")
    if "indicator" in data:
        entry.indicator = data.get("indicator")
    if "minus" in data:
        entry.minus = data.get("minus")
    db.session.commit()
    return '', 204


@objects_bp.route('/until_conditionals/<int:until_id>', methods=['DELETE'])
def delete_until_conditional(until_id):
    entry = UntilConditional.query.get(until_id)
    if not entry:
        return jsonify({"error": "Until conditional not found"}), 404

    impacted = []
    if entry.object_field_id is not None:
        impacted = [entry.object_field_id]

    db.session.delete(entry)
    db.session.commit()
    return jsonify({"impacted_object_field_ids": impacted}), 200


@objects_bp.route('/object_fields/<int:field_id>/conditional_fields', methods=['GET'])
def list_conditional_fields_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    entries = ConditionalField.query.filter_by(object_field_id=field_id).all()
    return jsonify({
        "num_conditional_fields": len(entries),
        "conditional_fields": [conditional_field_docx_dict(entry) for entry in entries],
    }), 200


@objects_bp.route('/object_fields/<int:field_id>/conditional_fields', methods=['POST'])
def add_conditional_field_for_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_conditional_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    tuple_ids = _extract_list_field(data, ["conditional_tuple_ids"])
    entry = ConditionalField(
        conditional_and=data.get("conditional_and"),
        conditional_or=data.get("conditional_or"),
        object_field_id=field_id,
    )
    db.session.add(entry)
    db.session.flush()

    apply_error = _apply_conditional_tuples(entry, tuple_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"conditional_field_id": entry.id}), 201


@objects_bp.route('/object_fields/<int:field_id>/conditional_fields', methods=['PUT'])
def associate_conditional_field_to_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    conditional_id = data.get("conditional_field_id")
    if conditional_id is None:
        return jsonify({"error": "conditional_field_id is required"}), 400

    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    entry.object_field_id = field_id
    db.session.commit()
    return '', 204


@objects_bp.route('/object_fields/<int:field_id>/conditional_fields', methods=['DELETE'])
def disassociate_conditional_field_from_field(field_id):
    field = ObjectField.query.get(field_id)
    if not field:
        return jsonify({"error": "Object field not found"}), 404

    data = request.get_json() or {}
    conditional_id = data.get("conditional_field_id")
    if conditional_id is None:
        return jsonify({"error": "conditional_field_id is required"}), 400

    entry = ConditionalField.query.get(conditional_id)
    if not entry or entry.object_field_id != field_id:
        return jsonify({"error": "Conditional field not associated with object field"}), 404

    entry.object_field_id = None
    db.session.commit()
    return '', 204


@objects_bp.route('/conditional_fields', methods=['GET'])
def list_conditional_fields():
    entries = ConditionalField.query.all()
    return jsonify({
        "num_conditional_fields": len(entries),
        "conditional_fields": [conditional_field_docx_dict(entry) for entry in entries],
    }), 200


@objects_bp.route('/conditional_fields', methods=['POST'])
def create_conditional_field():
    data = request.get_json() or {}
    error_response, error_code = validate_conditional_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    object_field_id = data.get("object_field_id")
    if object_field_id is not None:
        field = ObjectField.query.get(object_field_id)
        if not field:
            return jsonify({"error": "Object field not found"}), 404

    tuple_ids = _extract_list_field(data, ["conditional_tuple_ids"])
    entry = ConditionalField(
        conditional_and=data.get("conditional_and"),
        conditional_or=data.get("conditional_or"),
        object_field_id=object_field_id,
    )
    db.session.add(entry)
    db.session.flush()

    apply_error = _apply_conditional_tuples(entry, tuple_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"conditional_field_id": entry.id}), 201


@objects_bp.route('/conditional_fields/<int:conditional_id>', methods=['GET'])
def get_conditional_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404
    return jsonify(conditional_field_docx_dict(entry)), 200


@objects_bp.route('/conditional_fields/<int:conditional_id>', methods=['PUT'])
def update_conditional_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_conditional_field_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

    tuple_ids = _extract_list_field(data, ["conditional_tuple_ids"])
    if "conditional_and" in data:
        entry.conditional_and = data.get("conditional_and")
    if "conditional_or" in data:
        entry.conditional_or = data.get("conditional_or")

    apply_error = _apply_conditional_tuples(entry, tuple_ids)
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return '', 204


@objects_bp.route('/conditional_fields/<int:conditional_id>', methods=['DELETE'])
def delete_conditional_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    impacted = []
    if entry.object_field_id is not None:
        impacted = [entry.object_field_id]

    db.session.delete(entry)
    db.session.commit()
    return jsonify({"impacted_object_field_ids": impacted}), 200


@objects_bp.route('/conditional_fields/<int:conditional_id>/conditional_tuples', methods=['GET'])
def list_conditional_tuples_for_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    tuples = ConditionalTuple.query.filter_by(conditional_field_id=conditional_id).all()
    return jsonify({
        "num_conditional_tuples": len(tuples),
        "conditional_tuples": [conditional_tuple_docx_dict(item) for item in tuples],
    }), 200


@objects_bp.route('/conditional_fields/<int:conditional_id>/conditional_tuples', methods=['POST'])
def add_conditional_tuple_for_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_conditional_tuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    tup = ConditionalTuple(
        indicator=data.get("indicator"),
        operator=data.get("operator"),
        value=data.get("value"),
        conditional_field_id=conditional_id,
    )
    db.session.add(tup)
    db.session.commit()
    return jsonify({"conditional_tuple_id": tup.id}), 201


@objects_bp.route('/conditional_fields/<int:conditional_id>/conditional_tuples', methods=['PUT'])
def associate_conditional_tuple_to_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    data = request.get_json() or {}
    tuple_id = data.get("conditional_tuple_id")
    if tuple_id is None:
        return jsonify({"error": "conditional_tuple_id is required"}), 400

    tup = ConditionalTuple.query.get(tuple_id)
    if not tup:
        return jsonify({"error": "Conditional tuple not found"}), 404

    tup.conditional_field_id = conditional_id
    db.session.commit()
    return '', 204


@objects_bp.route('/conditional_fields/<int:conditional_id>/conditional_tuples', methods=['DELETE'])
def disassociate_conditional_tuple_from_field(conditional_id):
    entry = ConditionalField.query.get(conditional_id)
    if not entry:
        return jsonify({"error": "Conditional field not found"}), 404

    data = request.get_json() or {}
    tuple_id = data.get("conditional_tuple_id")
    if tuple_id is None:
        return jsonify({"error": "conditional_tuple_id is required"}), 400

    tup = ConditionalTuple.query.get(tuple_id)
    if not tup or tup.conditional_field_id != conditional_id:
        return jsonify({"error": "Conditional tuple not associated with conditional field"}), 404

    tup.conditional_field_id = None
    db.session.commit()
    return '', 204


@objects_bp.route('/conditional_tuples', methods=['GET'])
def list_conditional_tuples():
    tuples = ConditionalTuple.query.all()
    return jsonify({
        "num_conditional_tuples": len(tuples),
        "conditional_tuples": [conditional_tuple_docx_dict(item) for item in tuples],
    }), 200


@objects_bp.route('/conditional_tuples', methods=['POST'])
def create_conditional_tuple():
    data = request.get_json() or {}
    error_response, error_code = validate_conditional_tuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    conditional_field_id = data.get("conditional_field_id")
    if conditional_field_id is not None:
        field = ConditionalField.query.get(conditional_field_id)
        if not field:
            return jsonify({"error": "Conditional field not found"}), 404

    tup = ConditionalTuple(
        indicator=data.get("indicator"),
        operator=data.get("operator"),
        value=data.get("value"),
        conditional_field_id=conditional_field_id,
    )
    db.session.add(tup)
    db.session.commit()
    return jsonify({"conditional_tuple_id": tup.id}), 201


@objects_bp.route('/conditional_tuples/<int:tuple_id>', methods=['GET'])
def get_conditional_tuple(tuple_id):
    tup = ConditionalTuple.query.get(tuple_id)
    if not tup:
        return jsonify({"error": "Conditional tuple not found"}), 404
    return jsonify(conditional_tuple_docx_dict(tup)), 200


@objects_bp.route('/conditional_tuples/<int:tuple_id>', methods=['PUT'])
def update_conditional_tuple(tuple_id):
    tup = ConditionalTuple.query.get(tuple_id)
    if not tup:
        return jsonify({"error": "Conditional tuple not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_conditional_tuple_data(data, is_update=True)
    if error_response:
        return jsonify(error_response), error_code

    if "indicator" in data:
        tup.indicator = data.get("indicator")
    if "operator" in data:
        tup.operator = data.get("operator")
    if "value" in data:
        tup.value = data.get("value")
    db.session.commit()
    return '', 204


@objects_bp.route('/conditional_tuples/<int:tuple_id>', methods=['DELETE'])
def delete_conditional_tuple(tuple_id):
    tup = ConditionalTuple.query.get(tuple_id)
    if not tup:
        return jsonify({"error": "Conditional tuple not found"}), 404

    impacted = []
    if tup.conditional_field_id is not None:
        impacted = [tup.conditional_field_id]

    db.session.delete(tup)
    db.session.commit()
    return jsonify({"impacted_conditional_field_ids": impacted}), 200
