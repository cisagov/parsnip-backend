from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Configuration, UserType, PortTuple, PARSNIP_VERSION
from validators import validate_configuration_data, validate_usertype_data, validate_porttuple_data

configurations_bp = Blueprint('configurations', __name__)

@configurations_bp.route('/configurations', methods=['GET'])
def get_all_configurations():
    """List all configurations.

    Returns 200 with an array of configuration dicts.
    """
    configurations = Configuration.query.all()
    return jsonify([config.as_dict() for config in configurations]), 200

@configurations_bp.route('/configurations/<string:parser_name>', methods=['GET'])
def get_configuration(parser_name):
    """Get a configuration by parser_name. Returns 200 or 404."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    return jsonify(config.as_dict()), 200

@configurations_bp.route('/configurations', methods=['POST'])
def create_configuration():
    """Create a configuration.

    Expects JSON with parser_name and related fields; applies defaults
    and validates via validate_configuration_data.
    Returns 201, 400, or 409 if duplicate.
    """
    data = request.get_json()

    logging.info(f"POST /configurations with data: {data}")
    
    if not data or 'parser_name' not in data:
        return jsonify({"error": "parser_name is required"}), 400
    
    parser_name = data['parser_name']
    
    # Check if configuration already exists
    existing_config = Configuration.query.filter_by(parser_name=parser_name).first()
    if existing_config:
        return jsonify({"error": f"Configuration with parser_name '{parser_name}' already exists"}), 409
    
    # Apply defaults for required fields if not provided
    data.setdefault('entry_point', '')
    data.setdefault('uses_tcp_ip', True)
    data.setdefault('uses_layer_2', False)
    data.setdefault('uses_udp', False)
    
    error_response, error_code = validate_configuration_data(data)
    if error_response:
        logging.error(f"Validation error for {parser_name}: {error_response}")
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
        long_description=data.get("long_description", "")
    )
    
    # Handle port_tuples if provided
    if 'port_tuples' in data:
        for pt_data in data['port_tuples']:
            new_port_tuple = PortTuple(
                protocol=pt_data['protocol'],
                port=pt_data['port']
            )
            config.port_tuples.append(new_port_tuple)
    
    db.session.add(config)
    db.session.commit()
    
    logging.info(f"Created configuration '{parser_name}' with id {config.id}")
    return jsonify({"message": f"Configuration '{parser_name}' created successfully.", "id": config.id}), 201

@configurations_bp.route('/configurations/<string:parser_name>/download', methods=['GET'])
def download_configuration_il(parser_name):
    """Download a single configuration as a zip (custom export format)."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    raw_dict = config.as_dict()
    custom_dict = {
        "ParsnipVersion": PARSNIP_VERSION,
        "Protocol": raw_dict["parser_name"],
        "protocolShortDescription": raw_dict["short_description"],
        "protocolLongDescription": raw_dict["long_description"],
        "Ports": [ut.as_dict(custom_keys=True) for ut in config.port_tuples],
        "usesTCP": raw_dict["uses_tcp_ip"],
        "usesUDP": raw_dict["uses_udp"],
        "usesLayer2": raw_dict["uses_layer_2"],
        "CustomFieldTypes": [ut.as_dict(custom_keys=True) for ut in config.user_types],
        "EntryPoint": raw_dict["entry_point"],
        "Scopes": raw_dict["scope"]
    }

    il_content = json.dumps(custom_dict, indent=2)
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.writestr(f"config.json", il_content)
    memory_file.seek(0)

    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f"{parser_name}.zip"
    )

@configurations_bp.route('/configurations/<string:parser_name>', methods=['PUT'])
def update_configuration(parser_name):
    """Update a configuration by parser_name. Returns 200 or 404."""
    data = request.get_json()

    logging.info(f"PUT /configurations/{parser_name} with data: {data}")
    
    data['parser_name'] = parser_name

    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    error_response, error_code = validate_configuration_data(data)
    if error_response:
        logging.error(f"Validation error for {parser_name}: {error_response}")
        return jsonify(error_response), error_code

    config.entry_point = data.get('entry_point', config.entry_point)
    config.uses_tcp_ip = data.get('uses_tcp_ip', config.uses_tcp_ip)
    config.uses_layer_2 = data.get('uses_layer_2', config.uses_layer_2)
    config.ethernet_protocol_number = data.get('ethernet_protocol_number', config.ethernet_protocol_number)
    
    # Handle port_tuples update - clear existing and create new instances
    if 'port_tuples' in data:
        # Clear existing port tuples
        config.port_tuples.clear()
        # Create new PortTuple instances from the data
        for pt_data in data['port_tuples']:
            new_port_tuple = PortTuple(
                protocol=pt_data['protocol'],
                port=pt_data['port']
            )
            config.port_tuples.append(new_port_tuple)
    
    config.scope = data.get('scope', config.scope)
    config.short_description = data.get('short_description', config.short_description)
    config.long_description = data.get('long_description', config.long_description)
    config.uses_udp = data.get('uses_udp', config.uses_udp)

    db.session.commit()
    return jsonify({"message": "Configuration updated."}), 200

@configurations_bp.route('/configurations/<string:parser_name>', methods=['DELETE'])
def delete_configuration(parser_name):
    """Delete a configuration and cascade resources. Returns 204 or 404."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    db.session.delete(config)
    db.session.commit()
    return '', 204

@configurations_bp.route('/porttuples', methods=['GET'])
def get_porttuples():
    """List all port tuples. Returns 200."""
    porttuples = PortTuple.query.all()
    return jsonify([pt.as_dict() for pt in porttuples]), 200

@configurations_bp.route('/porttuples/<int:id>', methods=['GET'])
def get_porttuple(id):
    """Get a single port tuple by id. Returns 200 or 404."""
    porttuple = PortTuple.query.get_or_404(id)
    return jsonify(porttuple.as_dict()), 200

@configurations_bp.route('/porttuples', methods=['POST'])
def add_porttuple():
    """Create a port tuple. Returns 201 or 400 on validation error."""
    data = request.get_json()
    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_porttuple = PortTuple(
        protocol=data.get("protocol"),
        port=data.get("port"),
        configuration_id=data.get("configuration_id")
    )
    db.session.add(new_porttuple)
    db.session.commit()
    return jsonify({"message": f"PortTuple '{new_porttuple.protocol}' added successfully.", "id": new_porttuple.id}), 201

@configurations_bp.route('/porttuples/<int:id>', methods=['PUT'])
def update_porttuple(id):
    """Update a port tuple by id. Returns 204 or 404."""
    porttuple = PortTuple.query.get_or_404(id)
    data = request.get_json()
    error_response, error_code = validate_porttuple_data(data)
    if error_response:
        return jsonify(error_response), error_code

    porttuple.protocol = data.get("protocol", porttuple.protocol)
    porttuple.port = data.get("port", porttuple.port)
    porttuple.configuration_id = data.get("configuration_id", porttuple.configuration_id)
    db.session.commit()
    return '', 204

@configurations_bp.route('/porttuples/<int:id>', methods=['DELETE'])
def delete_porttuple(id):
    """Delete a port tuple. Returns 204 or 404."""
    porttuple = PortTuple.query.get_or_404(id)
    db.session.delete(porttuple)
    db.session.commit()
    return '', 204

@configurations_bp.route('/usertypes', methods=['GET'])
def get_usertypes():
    """List all user-defined types. Returns 200."""
    usertypes = UserType.query.all()
    return jsonify([ut.as_dict() for ut in usertypes]), 200

@configurations_bp.route('/usertypes/<int:id>', methods=['GET'])
def get_usertype(id):
    """Get a user-defined type by id. Returns 200 or 404."""
    usertype = UserType.query.get_or_404(id)
    return jsonify(usertype.as_dict()), 200

@configurations_bp.route('/usertypes', methods=['POST'])
def add_usertype():
    """Create a user-defined type. Returns 201 or 400 on validation error."""
    data = request.get_json()
    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_usertype = UserType(
        type_name=data["type_name"],
        func_name=data.get("func_name"),
        return_type=data.get("return_type"),
        configuration_id=data.get("configuration_id")
    )
    db.session.add(new_usertype)
    db.session.commit()
    return jsonify({"message": f"UserType '{new_usertype.type_name}' added successfully.", "id": new_usertype.id}), 201

@configurations_bp.route('/usertypes/<int:id>', methods=['PUT'])
def update_usertype(id):
    """Update a user-defined type by id. Returns 204 or 404."""
    usertype = UserType.query.get_or_404(id)
    data = request.get_json()
    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    usertype.type_name = data["type_name"]
    usertype.func_name = data.get("func_name", usertype.func_name)
    usertype.return_type = data.get("return_type", usertype.return_type)
    usertype.configuration_id = data.get("configuration_id", usertype.configuration_id)
    db.session.commit()
    return '', 204

@configurations_bp.route('/usertypes/<int:id>', methods=['DELETE'])
def delete_usertype(id):
    """Delete a user-defined type by id. Returns 204 or 404."""
    usertype = UserType.query.get_or_404(id)
    db.session.delete(usertype)
    db.session.commit()
    return '', 204
