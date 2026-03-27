from flask import Blueprint, jsonify, request

from models import (
    db,
    Dependency,
    Switch,
    Object,
    object_dependency_associations,
    switch_dependency_associations,
)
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


def _reject_parent_tracking(field_name: str):
    return (
        jsonify({
            "error": (
                f"'{field_name}' is not supported on this route; "
                "associate dependencies from /objects/{object_id}/dependencies "
                "or /switches/{switch_id}/dependencies"
            )
        }),
        400,
    )


def _associate_dependency_with_switch(switch_id: int, dependency_id: int):
    db.session.execute(
        switch_dependency_associations.delete().where(
            switch_dependency_associations.c.dependency_id == dependency_id
        )
    )
    db.session.execute(
        switch_dependency_associations.insert(),
        [{"switch_id": switch_id, "dependency_id": dependency_id}],
    )


def _associate_dependency_with_object(object_id: int, dependency_id: int):
    db.session.execute(
        object_dependency_associations.delete().where(
            object_dependency_associations.c.dependency_id == dependency_id
        )
    )
    db.session.execute(
        object_dependency_associations.insert(),
        [{"object_id": object_id, "dependency_id": dependency_id}],
    )


@dependencies_bp.route('/dependencies', methods=['GET'])
def list_dependencies():
    deps = Dependency.query.all()
    return jsonify({
        "num_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/dependencies', methods=['POST'])
def add_dependency():
    data = request.get_json() or {}
    for field_name in ("object_id", "switch_id"):
        if field_name in data:
            return _reject_parent_tracking(field_name)

    error_response, error_code = validate_dependency_data(data, require_fields=True)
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
    for field_name in ("object_id", "switch_id"):
        if field_name in data:
            return _reject_parent_tracking(field_name)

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

    objects_impacted = [obj.id for obj in dep.objects]
    switches_impacted = [switch.id for switch in dep.switches]

    db.session.delete(dep)
    db.session.commit()
    return jsonify({
        "impacted_object_ids": objects_impacted,
        "impacted_switch_ids": switches_impacted,
    }), 200


@dependencies_bp.route('/switches/<int:switch_id>/dependencies', methods=['GET'])
def list_dependencies_for_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    deps = switch.dependencies
    return jsonify({
        "num_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/switches/<int:switch_id>/dependencies', methods=['PUT'])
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

    _associate_dependency_with_switch(switch.id, dep.id)
    db.session.commit()
    return '', 204


@dependencies_bp.route('/switches/<int:switch_id>/dependencies', methods=['DELETE'])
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

    association = (
        db.session.query(switch_dependency_associations.c.dependency_id)
        .filter(switch_dependency_associations.c.switch_id == switch.id)
        .filter(switch_dependency_associations.c.dependency_id == dep.id)
        .first()
    )
    if not association:
        return jsonify({"error": "Dependency not associated with this switch"}), 404

    db.session.execute(
        switch_dependency_associations.delete()
        .where(switch_dependency_associations.c.switch_id == switch.id)
        .where(switch_dependency_associations.c.dependency_id == dep.id)
    )
    db.session.commit()
    return '', 204


@dependencies_bp.route('/objects/<int:object_id>/dependencies', methods=['GET'])
def list_dependencies_for_object(object_id: int):
    obj, error = _get_object(object_id)
    if error:
        return error

    deps = obj.depends_on
    return jsonify({
        "num_dependencies": len(deps),
        "dependencies": [dependency_docx_dict(dep) for dep in deps],
    }), 200


@dependencies_bp.route('/objects/<int:object_id>/dependencies', methods=['PUT'])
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

    _associate_dependency_with_object(obj.id, dep.id)
    db.session.commit()
    return '', 204


@dependencies_bp.route('/objects/<int:object_id>/dependencies', methods=['DELETE'])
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

    association = (
        db.session.query(object_dependency_associations.c.dependency_id)
        .filter(object_dependency_associations.c.object_id == obj.id)
        .filter(object_dependency_associations.c.dependency_id == dep.id)
        .first()
    )
    if not association:
        return jsonify({"error": "Dependency not associated with this object"}), 404

    db.session.execute(
        object_dependency_associations.delete()
        .where(object_dependency_associations.c.object_id == obj.id)
        .where(object_dependency_associations.c.dependency_id == dep.id)
    )
    db.session.commit()
    return '', 204
