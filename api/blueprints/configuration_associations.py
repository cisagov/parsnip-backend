from flask import Blueprint, jsonify, request

from models import db, Configuration, Copyright, PortTuple, Scope, UserType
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
        "number_of_port_tuples": len(port_tuples),
        "port_tuples": [pt.as_dict() for pt in port_tuples],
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
    return jsonify({"message": "Port tuple created", "id": pt.id}), 201


@configuration_assoc_bp.route('/scopes', methods=['GET'])
def list_scopes():
    scopes = Scope.query.all()
    return jsonify({
        "number_of_scopes": len(scopes),
        "scopes": [scope.as_dict() for scope in scopes],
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
    return jsonify({"message": "Scope created", "id": scope.id}), 201


@configuration_assoc_bp.route('/user_types', methods=['GET'])
def list_user_types():
    user_types = UserType.query.all()
    return jsonify({
        "number_of_user_types": len(user_types),
        "user_types": [ut.as_dict() for ut in user_types],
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
    return jsonify({"message": "User type created", "id": ut.id}), 201


@configuration_assoc_bp.route('/copyright', methods=['GET'])
def list_copyright():
    entries = Copyright.query.all()
    return jsonify({
        "number_of_copyright": len(entries),
        "copyright": [entry.as_dict() for entry in entries],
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
    return jsonify({"message": "Copyright created", "id": entry.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/port_tuple', methods=['GET'])
def list_configuration_port_tuples(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    port_tuples = config.port_tuples
    return jsonify({
        "number_of_port_tuples": len(port_tuples),
        "port_tuples": [pt.as_dict() for pt in port_tuples],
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
    return jsonify({"message": "Port tuple added", "id": pt.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/scope', methods=['GET'])
def list_configuration_scopes(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    scopes = config.scopes
    return jsonify({
        "number_of_scopes": len(scopes),
        "scopes": [scope.as_dict() for scope in scopes],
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
    return jsonify({"message": "Scope added", "id": scope.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/user_types', methods=['GET'])
def list_configuration_user_types(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    user_types = config.user_types
    return jsonify({
        "number_of_user_types": len(user_types),
        "user_types": [ut.as_dict() for ut in user_types],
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
    return jsonify({"message": "User type added", "id": ut.id}), 201


@configuration_assoc_bp.route('/configuration/<int:configuration_id>/copyright', methods=['GET'])
def list_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    entries = config.copyright
    return jsonify({
        "number_of_copyright": len(entries),
        "copyright": [entry.as_dict() for entry in entries],
    }), 200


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
    return jsonify({"message": "Copyright added", "id": entry.id}), 201
