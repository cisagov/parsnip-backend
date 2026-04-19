from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from models import (
    db,
    Bitfield,
    Configuration,
    Copyright,
    Enum,
    Object,
    Parser,
    PortTuple,
    Scope,
    Switch,
    UserType,
)
from scope_utils import ensure_scope
from serializers import (
    configuration_docx_dict,
    copyright_docx_dict,
    impacted_configurations,
    impacted_parsers_for_configuration_id,
    port_tuple_docx_dict,
    scope_docx_dict,
    user_type_docx_dict,
)
from validators import (
    validate_configuration_data,
    validate_porttuple_data,
    validate_usertype_data,
)


configuration_assoc_bp = Blueprint('configuration_associations', __name__)

CONFIGURATION_REQUIRED_FIELDS = [
    "entry_point",
    "uses_tcp",
    "uses_layer_2",
    "uses_udp",
    "version",
]


def _get_configuration(configuration_id):
    config = Configuration.query.get(configuration_id)
    if not config:
        return None, (jsonify({"error": "Configuration not found"}), 404)
    return config, None


def _configuration_validation_payload(data, config=None):
    copyright_id = None
    if config and config.copyright:
        copyright_id = config.copyright[0].id
    if "copyright_id" in data:
        copyright_id = data.get("copyright_id")

    return {
        "entry_point": data.get("entry_point", config.entry_point if config else None),
        "uses_tcp": data.get("uses_tcp", config.uses_tcp_ip if config else None),
        "uses_layer_2": data.get("uses_layer_2", config.uses_layer_2 if config else None),
        "uses_udp": data.get("uses_udp", config.uses_udp if config else None),
        "ethernet_protocol_number": data.get(
            "ethernet_protocol_number",
            config.ethernet_protocol_number if config else None,
        ),
        "version": data.get("version", config.version if config else None),
        "short_description": data.get(
            "short_description",
            config.short_description if config else None,
        ),
        "long_description": data.get(
            "long_description",
            config.long_description if config else None,
        ),
        "conversion_file": data.get(
            "conversion_file",
            config.conversion_file if config else None,
        ),
        "signature_file": data.get(
            "signature_file",
            config.signature_file if config else None,
        ),
        "gitignore": data.get("gitignore", config.gitignore if config else None),
        "user_type_ids": data.get(
            "user_type_ids",
            [user_type.id for user_type in config.user_types] if config else [],
        ),
        "port_tuple_ids": data.get(
            "port_tuple_ids",
            [port_tuple.id for port_tuple in config.port_tuples] if config else [],
        ),
        "copyright_id": copyright_id,
    }


def _apply_configuration_fields(config, payload):
    config.entry_point = payload["entry_point"]
    config.uses_tcp_ip = payload["uses_tcp"]
    config.uses_layer_2 = payload["uses_layer_2"]
    config.uses_udp = payload["uses_udp"]
    config.ethernet_protocol_number = payload.get("ethernet_protocol_number")
    config.version = payload.get("version")
    config.short_description = payload.get("short_description")
    config.long_description = payload.get("long_description")
    config.conversion_file = payload.get("conversion_file")
    config.signature_file = payload.get("signature_file")
    config.gitignore = payload.get("gitignore")


def _set_configuration_user_types(config, user_type_ids):
    if not isinstance(user_type_ids, list):
        return jsonify({"error": "user_type_ids must be a list"}), 400

    user_types = UserType.query.filter(UserType.id.in_(user_type_ids)).all() if user_type_ids else []
    if len(user_types) != len(user_type_ids):
        return jsonify({"error": "One or more user_type_ids not found"}), 404

    if user_type_ids:
        UserType.query.filter(
            UserType.configuration_id == config.id,
            ~UserType.id.in_(user_type_ids),
        ).update({"configuration_id": None}, synchronize_session=False)
    else:
        UserType.query.filter(UserType.configuration_id == config.id).update(
            {"configuration_id": None},
            synchronize_session=False,
        )

    for user_type in user_types:
        user_type.configuration_id = config.id

    return None


def _set_configuration_port_tuples(config, port_tuple_ids):
    if not isinstance(port_tuple_ids, list):
        return jsonify({"error": "port_tuple_ids must be a list"}), 400

    port_tuples = PortTuple.query.filter(PortTuple.id.in_(port_tuple_ids)).all() if port_tuple_ids else []
    if len(port_tuples) != len(port_tuple_ids):
        return jsonify({"error": "One or more port_tuple_ids not found"}), 404

    if port_tuple_ids:
        PortTuple.query.filter(
            PortTuple.configuration_id == config.id,
            ~PortTuple.id.in_(port_tuple_ids),
        ).update({"configuration_id": None}, synchronize_session=False)
    else:
        PortTuple.query.filter(PortTuple.configuration_id == config.id).update(
            {"configuration_id": None},
            synchronize_session=False,
        )

    for port_tuple in port_tuples:
        port_tuple.configuration_id = config.id

    return None


def _set_configuration_copyright(config, copyright_id):
    if copyright_id is None:
        Copyright.query.filter(Copyright.configuration_id == config.id).update(
            {"configuration_id": None},
            synchronize_session=False,
        )
        return None

    copyright_entry = Copyright.query.get(copyright_id)
    if not copyright_entry:
        return jsonify({"error": "Copyright not found"}), 404

    Copyright.query.filter(Copyright.configuration_id == config.id).update(
        {"configuration_id": None},
        synchronize_session=False,
    )
    copyright_entry.configuration_id = config.id
    return None


def _apply_configuration_associations(config, data):
    if "user_type_ids" in data:
        error = _set_configuration_user_types(config, data.get("user_type_ids") or [])
        if error:
            return error

    if "port_tuple_ids" in data:
        error = _set_configuration_port_tuples(config, data.get("port_tuple_ids") or [])
        if error:
            return error

    if "copyright_id" in data:
        error = _set_configuration_copyright(config, data.get("copyright_id"))
        if error:
            return error

    return None


def _create_configuration(data, *, commit=True):
    payload = _configuration_validation_payload(data)
    error_response, error_code = validate_configuration_data(
        payload,
        required_fields=CONFIGURATION_REQUIRED_FIELDS,
    )
    if error_response:
        return None, (jsonify(error_response), error_code)

    config = Configuration()
    _apply_configuration_fields(config, payload)
    db.session.add(config)
    db.session.flush()
    ensure_scope(configuration_id=config.id)

    association_error = _apply_configuration_associations(config, data)
    if association_error:
        db.session.rollback()
        return None, association_error

    if commit:
        db.session.commit()
    return config, None


def _update_configuration(config, data):
    payload = _configuration_validation_payload(data, config=config)
    error_response, error_code = validate_configuration_data(
        payload,
        required_fields=CONFIGURATION_REQUIRED_FIELDS,
    )
    if error_response:
        return None, (jsonify(error_response), error_code)

    _apply_configuration_fields(config, payload)

    association_error = _apply_configuration_associations(config, data)
    if association_error:
        db.session.rollback()
        return None, association_error

    ensure_scope(configuration_id=config.id)
    db.session.commit()
    return config, None


def _reject_configuration_id(field_name):
    return (
        jsonify(
            {
                "error": (
                    f"'{field_name}' is not supported on this route; "
                    "associate the resource from /configurations/{configuration_id}/..."
                )
            }
        ),
        400,
    )


@configuration_assoc_bp.route('/configurations', methods=['GET'])
def list_configurations():
    configurations = Configuration.query.all()
    return jsonify({
        "num_of_configurations": len(configurations),
        "configurations": [configuration_docx_dict(config) for config in configurations],
    }), 200


@configuration_assoc_bp.route('/configurations', methods=['POST'])
def create_configuration():
    config, error = _create_configuration(request.get_json() or {})
    if error:
        return error
    return jsonify({"configuration_id": config.id}), 201


@configuration_assoc_bp.route('/configurations/<int:configuration_id>', methods=['GET'])
def get_configuration(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error
    return jsonify(configuration_docx_dict(config)), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>', methods=['PUT'])
def update_configuration(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    updated, error = _update_configuration(config, request.get_json() or {})
    if error:
        return error
    return jsonify({"configuration_id": updated.id}), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>', methods=['DELETE'])
def delete_configuration(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    impacted_parser_names = impacted_parsers_for_configuration_id(config.id)
    Parser.query.filter(Parser.configuration_id == config.id).update(
        {"configuration_id": None},
        synchronize_session=False,
    )

    try:
        db.session.delete(config)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Configuration scopes are still referenced by resources"}), 409

    return jsonify({"impacted_parser_names": impacted_parser_names}), 200


@configuration_assoc_bp.route('/port_tuples', methods=['GET'])
def list_port_tuples():
    port_tuples = PortTuple.query.all()
    return jsonify({
        "num_port_tuples": len(port_tuples),
        "port_tuples": [port_tuple_docx_dict(pt) for pt in port_tuples],
    }), 200


@configuration_assoc_bp.route('/port_tuples', methods=['POST'])
def create_port_tuple():
    data = request.get_json() or {}
    if "configuration_id" in data:
        return _reject_configuration_id("configuration_id")

    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    port_tuple = PortTuple(
        protocol=data.get("tcp_or_udp"),
        port=data.get("number"),
    )
    db.session.add(port_tuple)
    db.session.commit()
    return jsonify({"port_tuple_id": port_tuple.id}), 201


@configuration_assoc_bp.route('/port_tuples/<int:port_tuple_id>', methods=['GET'])
def get_port_tuple(port_tuple_id):
    port_tuple = PortTuple.query.get(port_tuple_id)
    if not port_tuple:
        return jsonify({"error": "Port tuple not found"}), 404
    return jsonify(port_tuple_docx_dict(port_tuple)), 200


@configuration_assoc_bp.route('/port_tuples/<int:port_tuple_id>', methods=['PUT'])
def update_port_tuple(port_tuple_id):
    port_tuple = PortTuple.query.get(port_tuple_id)
    if not port_tuple:
        return jsonify({"error": "Port tuple not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    port_tuple.protocol = data.get("tcp_or_udp")
    port_tuple.port = data.get("number")
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/port_tuples/<int:port_tuple_id>', methods=['DELETE'])
def delete_port_tuple(port_tuple_id):
    port_tuple = PortTuple.query.get(port_tuple_id)
    if not port_tuple:
        return jsonify({"error": "Port tuple not found"}), 404

    impacted_parser_names = impacted_parsers_for_configuration_id(port_tuple.configuration_id)
    db.session.delete(port_tuple)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted_parser_names}), 200


@configuration_assoc_bp.route('/scopes', methods=['GET'])
def list_scopes():
    scopes = Scope.query.all()
    return jsonify({
        "num_scopes": len(scopes),
        "scopes": [scope_docx_dict(scope) for scope in scopes],
    }), 200


@configuration_assoc_bp.route('/scopes', methods=['POST'])
def create_scope():
    data = request.get_json() or {}
    if "configuration_id" in data:
        return _reject_configuration_id("configuration_id")

    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "name is required"}), 400

    scope = Scope(name=name)
    db.session.add(scope)
    db.session.commit()
    return jsonify({"scope_id": scope.id}), 201


@configuration_assoc_bp.route('/scopes/<int:scope_id>', methods=['GET'])
def get_scope(scope_id):
    scope = Scope.query.get(scope_id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404
    return jsonify(scope_docx_dict(scope, include_id=True)), 200


@configuration_assoc_bp.route('/scopes/<int:scope_id>', methods=['PUT'])
def update_scope(scope_id):
    scope = Scope.query.get(scope_id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404

    data = request.get_json() or {}
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify({"error": "name is required"}), 400

    scope.name = name
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/scopes/<int:scope_id>', methods=['DELETE'])
def delete_scope(scope_id):
    scope = Scope.query.get(scope_id)
    if not scope:
        return jsonify({"error": "Scope not found"}), 404

    impacted_parser_names = impacted_parsers_for_configuration_id(scope.configuration_id)
    try:
        db.session.delete(scope)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Scope is still referenced by resources"}), 409

    return jsonify({"impacted_parser_names": impacted_parser_names}), 200


@configuration_assoc_bp.route('/user_types', methods=['GET'])
def list_user_types():
    user_types = UserType.query.all()
    return jsonify({
        "num_user_types": len(user_types),
        "user_types": [user_type_docx_dict(user_type) for user_type in user_types],
    }), 200


@configuration_assoc_bp.route('/user_types', methods=['POST'])
def create_user_type():
    data = request.get_json() or {}
    if "configuration_id" in data:
        return _reject_configuration_id("configuration_id")

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    user_type = UserType(
        type_name=data.get("type_name"),
        func_name=data.get("function_name"),
        return_type=data.get("return_type"),
    )
    db.session.add(user_type)
    db.session.commit()
    return jsonify({"user_type_id": user_type.id}), 201


@configuration_assoc_bp.route('/user_types/<int:user_type_id>', methods=['GET'])
def get_user_type(user_type_id):
    user_type = UserType.query.get(user_type_id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404
    return jsonify(user_type_docx_dict(user_type, include_id=True)), 200


@configuration_assoc_bp.route('/user_types/<int:user_type_id>', methods=['PUT'])
def update_user_type(user_type_id):
    user_type = UserType.query.get(user_type_id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404

    data = request.get_json() or {}
    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    user_type.type_name = data.get("type_name")
    user_type.func_name = data.get("function_name")
    user_type.return_type = data.get("return_type")
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/user_types/<int:user_type_id>', methods=['DELETE'])
def delete_user_type(user_type_id):
    user_type = UserType.query.get(user_type_id)
    if not user_type:
        return jsonify({"error": "User type not found"}), 404

    impacted_parser_names = impacted_parsers_for_configuration_id(user_type.configuration_id)
    db.session.delete(user_type)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted_parser_names}), 200


@configuration_assoc_bp.route('/copyright_entries', methods=['GET'])
def list_copyright():
    entries = Copyright.query.all()
    return jsonify({
        "num_copyright_entries": len(entries),
        "copyright_entries": [copyright_docx_dict(entry) for entry in entries],
    }), 200


@configuration_assoc_bp.route('/copyright_entries', methods=['POST'])
def create_copyright():
    data = request.get_json() or {}
    if "configuration_id" in data:
        return _reject_configuration_id("configuration_id")

    required = ["copyright_holder_name", "copyright_contact_email", "license"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    entry = Copyright(
        copyright_holder_name=data.get("copyright_holder_name"),
        copyright_contact_email=data.get("copyright_contact_email"),
        license=data.get("license"),
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({"copyright_id": entry.id}), 201


@configuration_assoc_bp.route('/copyright_entries/<int:copyright_id>', methods=['GET'])
def get_copyright(copyright_id):
    entry = Copyright.query.get(copyright_id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404
    return jsonify(copyright_docx_dict(entry)), 200


@configuration_assoc_bp.route('/copyright_entries/<int:copyright_id>', methods=['PUT'])
def update_copyright(copyright_id):
    entry = Copyright.query.get(copyright_id)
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


@configuration_assoc_bp.route('/copyright_entries/<int:copyright_id>', methods=['DELETE'])
def delete_copyright(copyright_id):
    entry = Copyright.query.get(copyright_id)
    if not entry:
        return jsonify({"error": "Copyright not found"}), 404

    impacted_parser_names = impacted_parsers_for_configuration_id(entry.configuration_id)
    impacted_configuration_ids = impacted_configurations([entry.configuration_id])
    db.session.delete(entry)
    db.session.commit()
    return jsonify({
        "impacted_parser_names": impacted_parser_names,
        "impacted_configurations": impacted_configuration_ids,
    }), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/port_tuples', methods=['GET'])
def list_configuration_port_tuples(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    return jsonify({
        "num_port_tuples": len(config.port_tuples),
        "port_tuples": [port_tuple_docx_dict(port_tuple) for port_tuple in config.port_tuples],
    }), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/port_tuples', methods=['POST'])
def add_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    port_tuple = PortTuple(
        protocol=data.get("tcp_or_udp"),
        port=data.get("number"),
        configuration_id=config.id,
    )
    db.session.add(port_tuple)
    db.session.commit()
    return jsonify({"port_tuple_id": port_tuple.id}), 201


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/port_tuples', methods=['PUT'])
def associate_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    port_tuple_id = data.get("port_tuple_id")
    if port_tuple_id is None:
        return jsonify({"error": "port_tuple_id is required"}), 400

    port_tuple = PortTuple.query.get(port_tuple_id)
    if not port_tuple:
        return jsonify({"error": "Port tuple not found"}), 404

    port_tuple.configuration_id = config.id
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/port_tuples', methods=['DELETE'])
def disassociate_configuration_port_tuple(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    port_tuple_id = data.get("port_tuple_id")
    if port_tuple_id is None:
        return jsonify({"error": "port_tuple_id is required"}), 400

    port_tuple = PortTuple.query.get(port_tuple_id)
    if not port_tuple or port_tuple.configuration_id != config.id:
        return jsonify({"error": "Port tuple not associated with configuration"}), 404

    port_tuple.configuration_id = None
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/scopes', methods=['GET'])
def list_configuration_scopes(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    return jsonify({
        "num_scopes": len(config.scopes),
        "scopes": [scope_docx_dict(scope) for scope in config.scopes],
    }), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/scopes', methods=['POST'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/scopes', methods=['PUT'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/scopes', methods=['DELETE'])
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

    # A scope referenced by any parser entity can't be detached — the FK
    # would still resolve but export iterates config.scopes for the name map,
    # so orphaned references would silently fall out of the emitted IL.
    usage = {
        "enums": Enum.query.filter_by(scope_id=scope_id).count(),
        "bitfields": Bitfield.query.filter_by(scope_id=scope_id).count(),
        "objects": Object.query.filter_by(scope_id=scope_id).count(),
        "switches": Switch.query.filter_by(scope_id=scope_id).count(),
    }
    if any(usage.values()):
        return jsonify({
            "error": "Scope still in use; remove dependent entities first",
            "scope_id": scope_id,
            "scope_name": scope.name,
            "usage": usage,
        }), 409

    scope.configuration_id = None
    db.session.commit()
    return '', 204


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/user_types', methods=['GET'])
def list_configuration_user_types(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    return jsonify({
        "num_user_types": len(config.user_types),
        "user_types": [user_type_docx_dict(user_type) for user_type in config.user_types],
    }), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/user_types', methods=['POST'])
def add_configuration_user_type(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    user_type = UserType(
        type_name=data.get("type_name"),
        func_name=data.get("function_name"),
        return_type=data.get("return_type"),
        configuration_id=config.id,
    )
    db.session.add(user_type)
    db.session.commit()
    return jsonify({"user_type_id": user_type.id}), 201


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/user_types', methods=['PUT'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/user_types', methods=['DELETE'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/copyright_entries', methods=['GET'])
def list_configuration_copyright(configuration_id):
    config, error = _get_configuration(configuration_id)
    if error:
        return error

    return jsonify({
        "num_copyright_entries": len(config.copyright),
        "copyright_entries": [copyright_docx_dict(entry) for entry in config.copyright],
    }), 200


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/copyright_entries', methods=['POST'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/copyright_entries', methods=['PUT'])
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


@configuration_assoc_bp.route('/configurations/<int:configuration_id>/copyright_entries', methods=['DELETE'])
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
