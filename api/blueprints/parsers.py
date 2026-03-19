from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from models import db, Parser, Configuration, Enum, Object, Bitfield, Switch, UserType, PortTuple, Copyright
from serializers import parser_docx_dict, configuration_docx_dict
from scope_utils import ensure_scope
from validators import validate_configuration_data


def _associate_parser_resources(parser, data):
    if "enum_ids" in data:
        enum_ids = data.get("enum_ids") or []
        if not isinstance(enum_ids, list):
            return jsonify({"error": "enum_ids must be a list"}), 400
        enums = Enum.query.filter(Enum.id.in_(enum_ids)).all() if enum_ids else []
        if len(enums) != len(enum_ids):
            return jsonify({"error": "One or more enums not found"}), 404
        Enum.query.filter(Enum.parser_id == parser.id, ~Enum.id.in_(enum_ids)).update(
            {"parser_id": None}, synchronize_session=False
        )
        for enum in enums:
            enum.parser_id = parser.id

    if "object_ids" in data:
        object_ids = data.get("object_ids") or []
        if not isinstance(object_ids, list):
            return jsonify({"error": "object_ids must be a list"}), 400
        objects = Object.query.filter(Object.id.in_(object_ids)).all() if object_ids else []
        if len(objects) != len(object_ids):
            return jsonify({"error": "One or more objects not found"}), 404
        Object.query.filter(Object.parser_id == parser.id, ~Object.id.in_(object_ids)).update(
            {"parser_id": None}, synchronize_session=False
        )
        for obj in objects:
            obj.parser_id = parser.id

    if "bitfield_ids" in data:
        bitfield_ids = data.get("bitfield_ids") or []
        if not isinstance(bitfield_ids, list):
            return jsonify({"error": "bitfield_ids must be a list"}), 400
        bitfields = Bitfield.query.filter(Bitfield.id.in_(bitfield_ids)).all() if bitfield_ids else []
        if len(bitfields) != len(bitfield_ids):
            return jsonify({"error": "One or more bitfields not found"}), 404
        Bitfield.query.filter(Bitfield.parser_id == parser.id, ~Bitfield.id.in_(bitfield_ids)).update(
            {"parser_id": None}, synchronize_session=False
        )
        for bitfield in bitfields:
            bitfield.parser_id = parser.id

    if "switch_ids" in data:
        switch_ids = data.get("switch_ids") or []
        if not isinstance(switch_ids, list):
            return jsonify({"error": "switch_ids must be a list"}), 400
        switches = Switch.query.filter(Switch.id.in_(switch_ids)).all() if switch_ids else []
        if len(switches) != len(switch_ids):
            return jsonify({"error": "One or more switches not found"}), 404
        Switch.query.filter(Switch.parser_id == parser.id, ~Switch.id.in_(switch_ids)).update(
            {"parser_id": None}, synchronize_session=False
        )
        for switch in switches:
            switch.parser_id = parser.id

    return None


parsers_bp = Blueprint('parsers', __name__)


@parsers_bp.route('/parsers', methods=['GET'])
def list_parsers():
    parsers = Parser.query.all()
    return jsonify({
        "num_parsers": len(parsers),
        "parsers": [parser_docx_dict(parser) for parser in parsers],
    }), 200


@parsers_bp.route('/parsers', methods=['POST'])
def create_parser():
    data = request.get_json() or {}
    parser_name = data.get('parser_name')
    if not parser_name or not isinstance(parser_name, str):
        return jsonify({"error": "parser_name is required"}), 400

    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if existing:
        return jsonify({"error": "Parser already exists"}), 409

    parser = Parser(parser_name=parser_name)
    if "configuration_id" in data:
        parser.configuration_id = data.get("configuration_id")

    db.session.add(parser)
    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error
    db.session.commit()
    return jsonify({"parser_id": parser.id}), 201


@parsers_bp.route('/parsers/<string:parser_name>', methods=['GET'])
def get_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404
    return jsonify(parser_docx_dict(parser)), 200


@parsers_bp.route('/parsers/<string:parser_name>', methods=['PUT'])
def update_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    data = request.get_json() or {}
    if "configuration_id" in data:
        parser.configuration_id = data.get("configuration_id")

    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error
    db.session.commit()
    return jsonify({"parser_id": parser.id}), 200


@parsers_bp.route('/parsers/<string:parser_name>', methods=['POST'])
def create_parser_with_name(parser_name):
    data = request.get_json() or {}
    if "parser_name" in data and data["parser_name"] != parser_name:
        return jsonify({"error": "parser_name in body must match URL"}), 400

    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if existing:
        return jsonify({"error": "Parser already exists"}), 409

    parser = Parser(parser_name=parser_name)
    if "configuration_id" in data:
        parser.configuration_id = data.get("configuration_id")

    db.session.add(parser)
    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error
    db.session.commit()
    return jsonify({"parser_id": parser.id}), 201


@parsers_bp.route('/parsers/<string:parser_name>', methods=['DELETE'])
def delete_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    db.session.delete(parser)
    db.session.commit()
    return '', 204


@parsers_bp.route('/parsers/<string:parser_name>/configuration', methods=['GET'])
def get_parser_configuration(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    if not parser.configuration_id:
        return jsonify({"error": "Parser has no configuration"}), 404

    config = Configuration.query.get(parser.configuration_id)
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    return jsonify(configuration_docx_dict(config)), 200


@parsers_bp.route('/parsers/<string:parser_name>/configuration', methods=['POST'])
def create_parser_configuration(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    if parser.configuration_id is not None:
        return jsonify({"error": "Parser already has a configuration"}), 409

    data = request.get_json() or {}
    data['parser_name'] = parser_name
    data.setdefault('port_tuple_ids', [])
    data.setdefault('user_type_ids', [])

    error_response, error_code = validate_configuration_data(
        data,
        required_fields=[
            "parser_name",
            "entry_point",
            "uses_tcp",
            "uses_layer_2",
            "uses_udp",
            "version",
        ],
    )
    if error_response:
        return jsonify(error_response), error_code

    config = Configuration(
        parser_name=parser_name,
        entry_point=data.get("entry_point", ""),
        uses_tcp_ip=data.get("uses_tcp", True),
        uses_layer_2=data.get("uses_layer_2", False),
        uses_udp=data.get("uses_udp", False),
        ethernet_protocol_number=data.get("ethernet_protocol_number"),
        short_description=data.get("short_description", ""),
        long_description=data.get("long_description", ""),
        conversion_file=data.get("conversion_file"),
        signature_file=data.get("signature_file"),
        gitignore=data.get("gitignore"),
        version=data.get("version"),
    )
    db.session.add(config)
    db.session.flush()
    ensure_scope(configuration_id=config.id)

    parser.configuration_id = config.id

    if "user_type_ids" in data:
        user_type_ids = data.get("user_type_ids") or []
        if not isinstance(user_type_ids, list):
            return jsonify({"error": "user_type_ids must be a list"}), 400
        user_types = UserType.query.filter(UserType.id.in_(user_type_ids)).all() if user_type_ids else []
        if len(user_types) != len(user_type_ids):
            return jsonify({"error": "One or more user_type_ids not found"}), 404
        for user_type in user_types:
            user_type.configuration_id = config.id

    if "port_tuple_ids" in data:
        port_tuple_ids = data.get("port_tuple_ids") or []
        if not isinstance(port_tuple_ids, list):
            return jsonify({"error": "port_tuple_ids must be a list"}), 400
        port_tuples = PortTuple.query.filter(PortTuple.id.in_(port_tuple_ids)).all() if port_tuple_ids else []
        if len(port_tuples) != len(port_tuple_ids):
            return jsonify({"error": "One or more port_tuple_ids not found"}), 404
        for port_tuple in port_tuples:
            port_tuple.configuration_id = config.id

    if "copyright_id" in data and data.get("copyright_id") is not None:
        copyright_entry = Copyright.query.get(data.get("copyright_id"))
        if not copyright_entry:
            return jsonify({"error": "Copyright not found"}), 404
        copyright_entry.configuration_id = config.id

    db.session.commit()

    return jsonify({"configuration_id": config.id}), 201


@parsers_bp.route('/parsers/<string:parser_name>/configuration', methods=['PUT'])
def update_parser_configuration(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    if not parser.configuration_id:
        return jsonify({"error": "Parser has no configuration"}), 404

    config = Configuration.query.get(parser.configuration_id)
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    data = request.get_json() or {}

    error_response, error_code = validate_configuration_data({
        "parser_name": parser_name,
        "entry_point": data.get("entry_point", config.entry_point),
        "uses_tcp": data.get("uses_tcp", config.uses_tcp_ip),
        "uses_layer_2": data.get("uses_layer_2", config.uses_layer_2),
        "uses_udp": data.get("uses_udp", config.uses_udp),
        "ethernet_protocol_number": data.get("ethernet_protocol_number", config.ethernet_protocol_number),
        "short_description": data.get("short_description", config.short_description),
        "long_description": data.get("long_description", config.long_description),
        "port_tuple_ids": data.get("port_tuple_ids", [pt.id for pt in config.port_tuples]),
        "user_type_ids": data.get("user_type_ids", [ut.id for ut in config.user_types]),
    })
    if error_response:
        return jsonify(error_response), error_code

    if "entry_point" in data:
        config.entry_point = data.get("entry_point")
    if "uses_tcp" in data:
        config.uses_tcp_ip = data.get("uses_tcp")
    if "uses_layer_2" in data:
        config.uses_layer_2 = data.get("uses_layer_2")
    if "uses_udp" in data:
        config.uses_udp = data.get("uses_udp")
    if "ethernet_protocol_number" in data:
        config.ethernet_protocol_number = data.get("ethernet_protocol_number")
    if "short_description" in data:
        config.short_description = data.get("short_description")
    if "long_description" in data:
        config.long_description = data.get("long_description")
    if "conversion_file" in data:
        config.conversion_file = data.get("conversion_file")
    if "signature_file" in data:
        config.signature_file = data.get("signature_file")
    if "gitignore" in data:
        config.gitignore = data.get("gitignore")
    if "version" in data:
        config.version = data.get("version")

    if "user_type_ids" in data:
        user_type_ids = data.get("user_type_ids") or []
        if not isinstance(user_type_ids, list):
            return jsonify({"error": "user_type_ids must be a list"}), 400
        user_types = UserType.query.filter(UserType.id.in_(user_type_ids)).all() if user_type_ids else []
        if len(user_types) != len(user_type_ids):
            return jsonify({"error": "One or more user_type_ids not found"}), 404
        UserType.query.filter(UserType.configuration_id == config.id, ~UserType.id.in_(user_type_ids)).update(
            {"configuration_id": None}, synchronize_session=False
        )
        for user_type in user_types:
            user_type.configuration_id = config.id

    if "port_tuple_ids" in data:
        port_tuple_ids = data.get("port_tuple_ids") or []
        if not isinstance(port_tuple_ids, list):
            return jsonify({"error": "port_tuple_ids must be a list"}), 400
        port_tuples = PortTuple.query.filter(PortTuple.id.in_(port_tuple_ids)).all() if port_tuple_ids else []
        if len(port_tuples) != len(port_tuple_ids):
            return jsonify({"error": "One or more port_tuple_ids not found"}), 404
        PortTuple.query.filter(PortTuple.configuration_id == config.id, ~PortTuple.id.in_(port_tuple_ids)).update(
            {"configuration_id": None}, synchronize_session=False
        )
        for port_tuple in port_tuples:
            port_tuple.configuration_id = config.id

    if "copyright_id" in data:
        if data.get("copyright_id") is None:
            Copyright.query.filter(Copyright.configuration_id == config.id).update(
                {"configuration_id": None}, synchronize_session=False
            )
        else:
            copyright_entry = Copyright.query.get(data.get("copyright_id"))
            if not copyright_entry:
                return jsonify({"error": "Copyright not found"}), 404
            Copyright.query.filter(Copyright.configuration_id == config.id).update(
                {"configuration_id": None}, synchronize_session=False
            )
            copyright_entry.configuration_id = config.id

    ensure_scope(configuration_id=config.id)

    db.session.commit()
    return jsonify({"configuration_id": config.id}), 200


@parsers_bp.route('/parsers/<string:parser_name>/configuration', methods=['DELETE'])
def delete_parser_configuration(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    if not parser.configuration_id:
        return jsonify({"error": "Parser has no configuration"}), 404

    config = Configuration.query.get(parser.configuration_id)
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    parser.configuration_id = None
    try:
        db.session.delete(config)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Configuration scopes are still referenced by resources"}), 409
    return '', 204
