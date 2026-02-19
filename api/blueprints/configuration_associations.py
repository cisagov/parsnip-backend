from flask import Blueprint, jsonify, request

from models import db, Configuration, Copyright, PortTuple, Scope, UserType
from serializers import (
    copyright_docx_dict,
    port_tuple_docx_dict,
    scope_docx_dict,
    user_type_docx_dict,
    impacted_parsers_for_configuration_id,
)
from validators import validate_porttuple_data, validate_usertype_data


configuration_assoc_bp = Blueprint('configuration_associations', __name__)


def _get_configuration(configuration_id):
    config = Configuration.query.get(configuration_id)
    if not config:
        return None, (jsonify({"error": "Configuration not found"}), 404)
    return config, None


@configuration_assoc_bp.route('/port_tuple', methods=['GET'])
def list_port_tuples():
    port_tuples = PortTuple.query.all()
    return jsonify({
        "number_of_objects": len(port_tuples),
        "port_tuples": [port_tuple_docx_dict(pt) for pt in port_tuples],
    }), 200


@configuration_assoc_bp.route('/port_tuple', methods=['POST'])
def create_port_tuple():
    data = request.get_json() or {}
    # map docx keys if provided
    if "tcp_or_udp" in data and "protocol" not in data:
        data["protocol"] = data.get("tcp_or_udp")
    if "number" in data and "port" not in data:
        data["port"] = data.get("number")

    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    pt = PortTuple(
        protocol=data.get("protocol"),
        port=data.get("port"),
        configuration_id=data.get("configuration_id"),
    )
    db.session.add(pt)
    db.session.commit()
    return jsonify({"port_tuple_id": pt.id}), 201


@configuration_assoc_bp.route('/port_tuple/<int:id>', methods=['GET'])
def get_port_tuple(id):
    pt = PortTuple.query.get(id)
    if not pt:
        return jsonify({"error": "Port tuple not found"}), 404
    return jsonify(port_tuple_docx_dict(pt)), 200


@configuration_assoc_bp.route('/port_tuple/<int:id>', methods=['PUT'])
def update_port_tuple(id):
    pt = PortTuple.query.get(id)
    if not pt:
        return jsonify({"error": "Port tuple not found"}), 404

    data = request.get_json() or {}
    if "tcp_or_udp" in data and "protocol" not in data:
        data["protocol"] = data.get("tcp_or_udp")
    if "number" in data and "port" not in data:
        data["port"] = data.get("number")

    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    pt.protocol = data.get("protocol")
    pt.port = data.get("port")
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/port_tuple/<int:id>', methods=['DELETE'])
def delete_port_tuple(id):
    pt = PortTuple.query.get(id)
    if not pt:
        return jsonify({"error": "Port tuple not found"}), 404

    impacted = impacted_parsers_for_configuration_id(pt.configuration_id)
    db.session.delete(pt)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200


@configuration_assoc_bp.route('/scopes', methods=['GET'])
def list_scopes():
    scopes = Scope.query.all()
    return jsonify({
        "number_of_objects": len(scopes),
        "scopes": [scope_docx_dict(scope) for scope in scopes],
    }), 200


@configuration_assoc_bp.route('/scopes', methods=['POST'])
def create_scope():
    data = request.get_json() or {}
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "name is required"}), 400

    scope = Scope(name=name, configuration_id=data.get("configuration_id"))
    db.session.add(scope)
    db.session.commit()
    return jsonify({"scope_id": scope.id}), 201


@configuration_assoc_bp.route('/scopes/<int:id>', methods=['GET'])
def get_scope(id):
    scope = Scope.query.get(id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404
    return jsonify(scope_docx_dict(scope, include_id=False)), 200


@configuration_assoc_bp.route('/scopes/<int:id>', methods=['PUT'])
def update_scope(id):
    scope = Scope.query.get(id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404

    data = request.get_json() or {}
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "name is required"}), 400
    scope.name = name
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/scopes/<int:id>', methods=['DELETE'])
def delete_scope(id):
    scope = Scope.query.get(id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404
    impacted = impacted_parsers_for_configuration_id(scope.configuration_id)
    db.session.delete(scope)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200


@configuration_assoc_bp.route('/user_types', methods=['GET'])
def list_user_types():
    user_types = UserType.query.all()
    return jsonify({
        "number_of_objects": len(user_types),
        "user_types": [user_type_docx_dict(ut) for ut in user_types],
    }), 200


@configuration_assoc_bp.route('/user_types', methods=['POST'])
def create_user_type():
    data = request.get_json() or {}
    if "function_name" in data and "func_name" not in data:
        data["func_name"] = data.get("function_name")

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    ut = UserType(
        type_name=data.get("type_name"),
        func_name=data.get("func_name"),
        return_type=data.get("return_type"),
        configuration_id=data.get("configuration_id"),
    )
    db.session.add(ut)
    db.session.commit()
    return jsonify({"user_type_id": ut.id}), 201


@configuration_assoc_bp.route('/user_types/<int:id>', methods=['GET'])
def get_user_type(id):
    user_type = UserType.query.get(id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404
    return jsonify(user_type_docx_dict(user_type, include_id=False)), 200


@configuration_assoc_bp.route('/user_types/<int:id>', methods=['PUT'])
def update_user_type(id):
    user_type = UserType.query.get(id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404

    data = request.get_json() or {}
    if "function_name" in data and "func_name" not in data:
        data["func_name"] = data.get("function_name")

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    user_type.type_name = data.get("type_name", user_type.type_name)
    if "func_name" in data:
        user_type.func_name = data.get("func_name")
    if "return_type" in data:
        user_type.return_type = data.get("return_type")
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/user_types/<int:id>', methods=['DELETE'])
def delete_user_type(id):
    user_type = UserType.query.get(id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404
    impacted = impacted_parsers_for_configuration_id(user_type.configuration_id)
    db.session.delete(user_type)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200


@configuration_assoc_bp.route('/copyright', methods=['GET'])
def list_copyright():
    entries = Copyright.query.all()
    return jsonify({
        "number_of_objects": len(entries),
        "copyright_values": [copyright_docx_dict(entry) for entry in entries],
    }), 200


@configuration_assoc_bp.route('/copyright', methods=['POST'])
def create_copyright():
    data = request.get_json() or {}
    required = ["copyright_holder_name", "copyright_contact_email", "license"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    entry = Copyright(
        copyright_holder_name=data.get("copyright_holder_name"),
        copyright_contact_email=data.get("copyright_contact_email"),
        license=data.get("license"),
        configuration_id=data.get("configuration_id"),
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"copyright_id": entry.id}), 201


@configuration_assoc_bp.route('/copyright/<int:id>', methods=['GET'])
def get_copyright(id):
    entry = Copyright.query.get(id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404
    return jsonify(copyright_docx_dict(entry)), 200


@configuration_assoc_bp.route('/copyright/<int:id>', methods=['PUT'])
def update_copyright(id):
    entry = Copyright.query.get(id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404

    data = request.get_json() or {}
    required = ["copyright_holder_name", "copyright_contact_email", "license"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    entry.copyright_holder_name = data.get("copyright_holder_name")
    entry.copyright_contact_email = data.get("copyright_contact_email")
    entry.license = data.get("license")
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/copyright/<int:id>', methods=['DELETE'])
def delete_copyright(id):
    entry = Copyright.query.get(id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404

    impacted = impacted_parsers_for_configuration_id(entry.configuration_id)
    db.session.delete(entry)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted}), 200


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/port_tuple', methods=['GET'])
def list_configuration_port_tuples(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    port_tuples = config.port_tuples
    return jsonify({
        "number_of_objects": len(port_tuples),
        "port_tuples": [port_tuple_docx_dict(pt) for pt in port_tuples],
    }), 200


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/port_tuple', methods=['POST'])
def add_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    if "tcp_or_udp" in data and "protocol" not in data:
        data["protocol"] = data.get("tcp_or_udp")
    if "number" in data and "port" not in data:
        data["port"] = data.get("number")

    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    pt = PortTuple(
        protocol=data.get("protocol"),
        port=data.get("port"),
        configuration_id=config.id,
    )
    db.session.add(pt)
    db.session.commit()
    return jsonify({"port_tuple_id": pt.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/port_tuple', methods=['PUT'])
def associate_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    port_tuple_id = data.get("port_tuple_id")
    if port_tuple_id is None:
        return jsonify({"error": "port_tuple_id is required"}), 400

    pt = PortTuple.query.get(port_tuple_id)
    if not pt:
        return jsonify({"error": "Port tuple not found"}), 404

    pt.configuration_id = config.id
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/port_tuple', methods=['DELETE'])
def disassociate_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    port_tuple_id = data.get("port_tuple_id")
    if port_tuple_id is None:
        return jsonify({"error": "port_tuple_id is required"}), 400

    pt = PortTuple.query.get(port_tuple_id)
    if not pt or pt.configuration_id != config.id:
        return jsonify({"error": "Port tuple not associated with configuration"}), 404

    pt.configuration_id = None
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/scope', methods=['GET'])
def list_configuration_scopes(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    scopes = config.scopes
    return jsonify({
        "number_of_objects": len(scopes),
        "scopes": [scope_docx_dict(scope) for scope in scopes],
    }), 200


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/scope', methods=['POST'])
def add_configuration_scope(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "name is required"}), 400

    scope = Scope(name=name, configuration_id=config.id)
    db.session.add(scope)
    db.session.commit()
    return jsonify({"scope_id": scope.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/scope', methods=['PUT'])
def associate_configuration_scope(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    scope_id = data.get("scope_id")
    if scope_id is None:
        return jsonify({"error": "scope_id is required"}), 400

    scope = Scope.query.get(scope_id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404

    scope.configuration_id = config.id
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/scope', methods=['DELETE'])
def disassociate_configuration_scope(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    scope_id = data.get("scope_id")
    if scope_id is None:
        return jsonify({"error": "scope_id is required"}), 400

    scope = Scope.query.get(scope_id)
    if not scope or scope.configuration_id != config.id:
        return jsonify({"error": "Scope not associated with configuration"}), 404

    scope.configuration_id = None
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/user_types', methods=['GET'])
def list_configuration_user_types(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    user_types = config.user_types
    return jsonify({
        "number_of_objects": len(user_types),
        "user_types": [user_type_docx_dict(ut) for ut in user_types],
    }), 200


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/user_types', methods=['POST'])
def add_configuration_user_type(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    if "function_name" in data and "func_name" not in data:
        data["func_name"] = data.get("function_name")

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    ut = UserType(
        type_name=data.get("type_name"),
        func_name=data.get("func_name"),
        return_type=data.get("return_type"),
        configuration_id=config.id,
    )
    db.session.add(ut)
    db.session.commit()
    return jsonify({"user_type_id": ut.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/user_types', methods=['PUT'])
def associate_configuration_user_type(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    user_type_id = data.get("user_type_id")
    if user_type_id is None:
        return jsonify({"error": "user_type_id is required"}), 400

    user_type = UserType.query.get(user_type_id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404

    user_type.configuration_id = config.id
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/user_types', methods=['DELETE'])
def disassociate_configuration_user_type(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    user_type_id = data.get("user_type_id")
    if user_type_id is None:
        return jsonify({"error": "user_type_id is required"}), 400

    user_type = UserType.query.get(user_type_id)
    if not user_type or user_type.configuration_id != config.id:
        return jsonify({"error": "User type not associated with configuration"}), 404

    user_type.configuration_id = None
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/copyright', methods=['GET'])
def list_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    if not config.copyright:
        return jsonify({"error": "Configuration has no copyright"}), 404
    entry = config.copyright[0]
    return jsonify(copyright_docx_dict(entry)), 200


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/copyright', methods=['POST'])
def add_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    required = ["copyright_holder_name", "copyright_contact_email", "license"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    entry = Copyright(
        copyright_holder_name=data.get("copyright_holder_name"),
        copyright_contact_email=data.get("copyright_contact_email"),
        license=data.get("license"),
        configuration_id=config.id,
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"copyright_id": entry.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/copyright', methods=['PUT'])
def associate_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    copyright_id = data.get("copyright_id")
    if copyright_id is None:
        return jsonify({"error": "copyright_id is required"}), 400

    entry = Copyright.query.get(copyright_id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404

    entry.configuration_id = config.id
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/copyright', methods=['DELETE'])
def disassociate_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    copyright_id = data.get("copyright_id")
    if copyright_id is None:
        return jsonify({"error": "copyright_id is required"}), 400

    entry = Copyright.query.get(copyright_id)
    if not entry or entry.configuration_id != config.id:
        return jsonify({"error": "Copyright not associated with configuration"}), 404

    entry.configuration_id = None
    db.session.commit()
    return '', 204
