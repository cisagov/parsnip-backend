from flask import Blueprint, jsonify, request

from blueprints.configuration_associations import _create_configuration
from models import db, Bitfield, Configuration, Enum, Object, Parser, Switch
from serializers import configuration_docx_dict, parser_docx_dict


parsers_bp = Blueprint('parsers', __name__)


def _get_parser(parser_id: int):
    parser = Parser.query.get(parser_id)
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _associate_parser_resources(parser, data):
    if "enum_ids" in data:
        enum_ids = data.get("enum_ids") or []
        if not isinstance(enum_ids, list):
            return jsonify({"error": "enum_ids must be a list"}), 400
        enums = Enum.query.filter(Enum.id.in_(enum_ids)).all() if enum_ids else []
        if len(enums) != len(enum_ids):
            return jsonify({"error": "One or more enums not found"}), 404
        Enum.query.filter(Enum.parser_id == parser.id, ~Enum.id.in_(enum_ids)).update(
            {"parser_id": None},
            synchronize_session=False,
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
            {"parser_id": None},
            synchronize_session=False,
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
            {"parser_id": None},
            synchronize_session=False,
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
            {"parser_id": None},
            synchronize_session=False,
        )
        for switch in switches:
            switch.parser_id = parser.id

    return None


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
        configuration_id = data.get("configuration_id")
        if configuration_id is not None:
            configuration = Configuration.query.get(configuration_id)
            if not configuration:
                return jsonify({"error": "Configuration not found"}), 404
        parser.configuration_id = configuration_id

    db.session.add(parser)
    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error

    db.session.commit()
    return jsonify({"parser_id": parser.id}), 201


@parsers_bp.route('/parsers/<int:parser_id>', methods=['GET'])
def get_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error
    return jsonify(parser_docx_dict(parser)), 200


@parsers_bp.route('/parsers/<int:parser_id>', methods=['PUT'])
def update_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    if "parser_name" not in data:
        return jsonify({"error": "parser_name is required"}), 400

    parser_name = data.get("parser_name")
    if not parser_name or not isinstance(parser_name, str):
        return jsonify({"error": "parser_name must be a string"}), 400

    existing = Parser.query.filter_by(parser_name=parser_name).first()
    if existing and existing.id != parser.id:
        return jsonify({"error": "Parser already exists"}), 409
    parser.parser_name = parser_name

    if "configuration_id" in data:
        configuration_id = data.get("configuration_id")
        if configuration_id is not None:
            configuration = Configuration.query.get(configuration_id)
            if not configuration:
                return jsonify({"error": "Configuration not found"}), 404
        parser.configuration_id = configuration_id

    error = _associate_parser_resources(parser, data)
    if error:
        db.session.rollback()
        return error

    db.session.commit()
    return jsonify({"parser_id": parser.id}), 200


@parsers_bp.route('/parsers/<int:parser_id>', methods=['DELETE'])
def delete_parser(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    db.session.delete(parser)
    db.session.commit()
    return '', 204


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['GET'])
def get_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 404

    config = Configuration.query.get(parser.configuration_id)
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    return jsonify(configuration_docx_dict(config)), 200


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['POST'])
def create_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is not None:
        return jsonify({"error": "Parser already has a configuration"}), 409

    config, error = _create_configuration(request.get_json() or {}, commit=False)
    if error:
        return error

    parser.configuration_id = config.id
    db.session.commit()
    return jsonify({"configuration_id": config.id}), 201


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['PUT'])
def associate_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    configuration_id = data.get("configuration_id")
    if configuration_id is None:
        return jsonify({"error": "configuration_id is required"}), 400

    configuration = Configuration.query.get(configuration_id)
    if not configuration:
        return jsonify({"error": "Configuration not found"}), 404

    parser.configuration_id = configuration.id
    db.session.commit()
    return '', 204


@parsers_bp.route('/parsers/<int:parser_id>/configuration', methods=['DELETE'])
def disassociate_parser_configuration(parser_id):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    if parser.configuration_id is None:
        return jsonify({"error": "Parser has no configuration"}), 404

    parser.configuration_id = None
    db.session.commit()
    return '', 204
