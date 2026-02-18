from flask import Blueprint, jsonify, request

from models import db, Parser, Configuration
from validators import validate_configuration_data


parsers_bp = Blueprint('parsers', __name__)


@parsers_bp.route('/parsers', methods=['GET'])
def list_parsers():
    parsers = Parser.query.all()
    return jsonify({
        "number_of_parsers": len(parsers),
        "parsers": [parser.as_dict() for parser in parsers],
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

    parser = Parser(
        parser_name=parser_name,
        configuration_id=data.get('configuration_id'),
    )
    db.session.add(parser)
    db.session.commit()
    return jsonify({"message": "Parser created", "id": parser.id}), 201


@parsers_bp.route('/parsers/<string:parser_name>', methods=['GET'])
def get_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404
    return jsonify(parser.as_dict()), 200


@parsers_bp.route('/parsers/<string:parser_name>', methods=['PUT'])
def update_parser(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    data = request.get_json() or {}
    if 'configuration_id' in data:
        parser.configuration_id = data.get('configuration_id')
    db.session.commit()
    return jsonify({"message": "Parser updated"}), 200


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

    return jsonify(config.as_dict()), 200


@parsers_bp.route('/parsers/<string:parser_name>/configuration', methods=['POST'])
def create_parser_configuration(parser_name):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return jsonify({"error": "Parser not found"}), 404

    if parser.configuration_id is not None:
        return jsonify({"error": "Parser already has a configuration"}), 409

    data = request.get_json() or {}
    data['parser_name'] = parser_name

    data.setdefault('entry_point', '')
    data.setdefault('uses_tcp_ip', True)
    data.setdefault('uses_layer_2', False)
    data.setdefault('uses_udp', False)

    error_response, error_code = validate_configuration_data(data)
    if error_response:
        return jsonify(error_response), error_code

    config = Configuration(
        parser_name=parser_name,
        entry_point=data.get("entry_point", ""),
        uses_tcp_ip=data.get("uses_tcp_ip", True),
        uses_layer_2=data.get("uses_layer_2", False),
        uses_udp=data.get("uses_udp", False),
        ethernet_protocol_number=data.get("ethernet_protocol_number"),
        scope=data.get("scope", ["general"]),
        short_description=data.get("short_description", ""),
        long_description=data.get("long_description", ""),
        conversion_file=data.get("conversion_file"),
        signature_file=data.get("signature_file"),
        gitignore=data.get("gitignore"),
    )
    db.session.add(config)
    db.session.flush()

    parser.configuration_id = config.id
    db.session.commit()

    return jsonify({"message": "Configuration created", "id": config.id}), 201
