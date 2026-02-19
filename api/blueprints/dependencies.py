from flask import Blueprint, jsonify, request

from models import db, Dependency, Switch, Object
from serializers import dependency_docx_dict
from validators import validate_dependency_data

dependencies_bp = Blueprint('dependencies', __name__)


def _get_dependency(dep_id: int):
    dep = Dependency.query.get(dep_id)
    if not dep:
        return None, (jsonify({"error": "Dependency not found"}), 404)
    return dep, None


def _get_switch(switch_id: int):
    switch = Switch.query.get(switch_id)
    if not switch:
        return None, (jsonify({"error": "Switch not found"}), 404)
    return switch, None


def _get_object(object_id: int):
    obj = Object.query.get(object_id)
    if not obj:
        return None, (jsonify({"error": "Object not found"}), 404)
    return obj, None


@dependencies_bp.route('/dependencies', methods=['GET'])
def list_dependencies():
    deps = Dependency.query.all()
    return jsonify({
        "number_of_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/dependencies', methods=['POST'])
def add_dependency():
    data = request.get_json() or {}
    error_response, error_code = validate_dependency_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    dep = Dependency(
        name=data.get("name"),
        type=data.get("type"),
        size=data.get("size"),
        reference_type=data.get("reference_type"),
        scope=data.get("scope"),
        description=data.get("description"),
        notes=data.get("notes"),
        endianness=data.get("endianness"),
    )

    if data.get("switch_id") is not None:
        switch, error = _get_switch(data.get("switch_id"))
        if error:
            return error
        dep.switch_id = switch.id

    if data.get("object_id") is not None:
        obj, error = _get_object(data.get("object_id"))
        if error:
            return error
        dep.object_id = obj.id

    db.session.add(dep)
    db.session.commit()
    return jsonify({"dependency_id": dep.id}), 201


@dependencies_bp.route('/dependencies/<int:dependency_id>', methods=['GET'])
def get_dependency(dependency_id: int):
    dep, error = _get_dependency(dependency_id)
    if error:
        return error

    return jsonify(dependency_docx_dict(dep)), 200


@dependencies_bp.route('/dependencies/<int:dependency_id>', methods=['PUT'])
def update_dependency(dependency_id: int):
    dep, error = _get_dependency(dependency_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_dependency_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    if "name" in data:
        dep.name = data.get("name")
    if "type" in data:
        dep.type = data.get("type")
    if "size" in data:
        dep.size = data.get("size")
    if "reference_type" in data:
        dep.reference_type = data.get("reference_type")
    if "scope" in data:
        dep.scope = data.get("scope")
    if "description" in data:
        dep.description = data.get("description")
    if "notes" in data:
        dep.notes = data.get("notes")
    if "endianness" in data:
        dep.endianness = data.get("endianness")

    db.session.commit()
    return '', 204


@dependencies_bp.route('/dependencies/<int:dependency_id>', methods=['DELETE'])
def delete_dependency(dependency_id: int):
    dep, error = _get_dependency(dependency_id)
    if error:
        return error

    objects_impacted = [dep.object_id] if dep.object_id is not None else []
    switches_impacted = [dep.switch_id] if dep.switch_id is not None else []

    db.session.delete(dep)
    db.session.commit()
    return jsonify({
        "objects_impacted": objects_impacted,
        "switches_impacted": switches_impacted,
    }), 200


@dependencies_bp.route('/dependencies/switch/<int:switch_id>', methods=['GET'])
def list_dependencies_for_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    deps = Dependency.query.filter_by(switch_id=switch.id).all()
    return jsonify({
        "number_of_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/dependencies/switch/<int:switch_id>', methods=['PUT'])
def associate_dependency_with_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    dep_id = data.get("dependency_id")
    if dep_id is None:
        return jsonify({"error": "dependency_id is required"}), 400

    dep, error = _get_dependency(dep_id)
    if error:
        return error

    dep.switch_id = switch.id
    db.session.commit()
    return '', 204


@dependencies_bp.route('/dependencies/switch/<int:switch_id>', methods=['DELETE'])
def disassociate_dependency_from_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    dep_id = data.get("dependency_id")
    if dep_id is None:
        return jsonify({"error": "dependency_id is required"}), 400

    dep, error = _get_dependency(dep_id)
    if error:
        return error

    if dep.switch_id != switch.id:
        return jsonify({"error": "Dependency not associated with this switch"}), 404

    dep.switch_id = None
    db.session.commit()
    return '', 204


@dependencies_bp.route('/dependencies/object/<int:object_id>', methods=['GET'])
def list_dependencies_for_object(object_id: int):
    obj, error = _get_object(object_id)
    if error:
        return error

    deps = Dependency.query.filter_by(object_id=obj.id).all()
    return jsonify({
        "number_of_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/dependencies/object/<int:object_id>', methods=['PUT'])
def associate_dependency_with_object(object_id: int):
    obj, error = _get_object(object_id)
    if error:
        return error

    data = request.get_json() or {}
    dep_id = data.get("dependency_id")
    if dep_id is None:
        return jsonify({"error": "dependency_id is required"}), 400

    dep, error = _get_dependency(dep_id)
    if error:
        return error

    dep.object_id = obj.id
    db.session.commit()
    return '', 204


@dependencies_bp.route('/dependencies/object/<int:object_id>', methods=['DELETE'])
def disassociate_dependency_from_object(object_id: int):
    obj, error = _get_object(object_id)
    if error:
        return error

    data = request.get_json() or {}
    dep_id = data.get("dependency_id")
    if dep_id is None:
        return jsonify({"error": "dependency_id is required"}), 400

    dep, error = _get_dependency(dep_id)
    if error:
        return error

    if dep.object_id != obj.id:
        return jsonify({"error": "Dependency not associated with this object"}), 404

    dep.object_id = None
    db.session.commit()
    return '', 204
