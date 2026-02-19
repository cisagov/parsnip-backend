from flask import Blueprint, jsonify, request, send_file
import json
import io
import zipfile
import logging

from models import db, Object, Switch, SwitchDefaultAction, Dependency, SwitchOption, Configuration
from validators import validate_switch_dependency_data

switches_bp = Blueprint('switches', __name__)

@switches_bp.route('/switches', methods=['GET'])
def get_all_switches():
    """List all switches across objects/configurations. Returns 200."""
    switches = Switch.query.all()
    return jsonify([switch.as_dict() for switch in switches]), 200

@switches_bp.route('/switches/download', methods=['GET'])
def download_switches_il():
    """Download all switches as zip (custom export)."""
    try:
        switches = Switch.query.all()
        switches_dict = [s.as_dict(custom_keys=True) for s in switches]
        il_content = json.dumps(switches_dict, indent=2)

        # Create zip in memory
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"switches.json", il_content)

        memory_file.seek(0)

        # Return the zip file
        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"switches.zip"
        )

    except Exception as e:
        logging.error(f"Error downloading switches: {e}")
        return {"error": str(e)}, 500

@switches_bp.route('/objects/<int:object_id>/switches', methods=['GET'])
def get_switches_for_object(object_id):
    """List switches for a given object id. Returns 200."""
    switches = Switch.query.filter_by(object_id=object_id).all()
    return jsonify([{
        "id": sw.id,
        "name": sw.name,
        "default_action": sw.default_action.as_dict() if sw.default_action else None,
        "until_condition": sw.until_condition
    } for sw in switches]), 200

@switches_bp.route('/objects/<int:object_id>/switches', methods=['POST'])
def create_switch(object_id):
    """Create a switch for an object. Returns 201 or 404 if object missing."""
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    new_switch = Switch(
        name=data["name"],
        object_id=object_id,
        until_condition=data.get("until_condition")
    )
    db.session.add(new_switch)
    db.session.commit()

    # Handle default action if provided
    default_action_data = data.get("default_action")
    if default_action_data:
        default_action = SwitchDefaultAction(
            switch_id=new_switch.id,
            type=default_action_data["type"],
            name=default_action_data["name"],
            description=default_action_data.get("description"),
            size=default_action_data.get("size"),
            notes=default_action_data.get("notes"),
            reference_type=default_action_data.get("reference_type"),
            element_type=default_action_data.get("element_type"),
            reference_scope=default_action_data.get("reference_scope"),
            until_condition=default_action_data.get("until_condition")
        )
        db.session.add(default_action)
        db.session.commit()

    return jsonify({"message": "Switch created", "id": new_switch.id}), 201

@switches_bp.route('/switches/<int:switch_id>', methods=['PUT'])
def update_switch(switch_id):
    """Update a switch and its default action. Returns 200 or 404."""
    switch = Switch.query.get(switch_id)
    if not switch:
        return jsonify({"error": "Switch not found"}), 404

    data = request.get_json()
    switch.name = data.get("name", switch.name)
    switch.until_condition = data.get("until_condition", switch.until_condition)

    # Update or create default action
    default_action_data = data.get("default_action")
    if default_action_data:
        if not switch.default_action:  # If no default action exists, create one
            default_action = SwitchDefaultAction(
                switch_id=switch.id,
                type=default_action_data["type"],
                name=default_action_data["name"],
                description=default_action_data.get("description"),
                size=default_action_data.get("size"),
                notes=default_action_data.get("notes"),
                reference_type=default_action_data.get("reference_type"),
                element_type=default_action_data.get("element_type"),
                reference_scope=default_action_data.get("reference_scope"),
                until_condition=default_action_data.get("until_condition")
            )
            db.session.add(default_action)
        else:  # If default action exists, update it
            switch.default_action.type = default_action_data["type"]
            switch.default_action.name = default_action_data["name"]
            switch.default_action.description = default_action_data.get("description")
            switch.default_action.size = default_action_data.get("size")
            switch.default_action.notes = default_action_data.get("notes")
            switch.default_action.reference_type = default_action_data.get("reference_type")
            switch.default_action.element_type = default_action_data.get("element_type")
            switch.default_action.reference_scope = default_action_data.get("reference_scope")
            switch.default_action.until_condition = default_action_data.get("until_condition")

    db.session.commit()
    return jsonify({"message": "Switch updated"}), 200

@switches_bp.route('/switches/<int:switch_id>', methods=['DELETE'])
def delete_switch(switch_id):
    """Delete a switch by id. Returns 204 or 404."""
    switch = Switch.query.get(switch_id)
    if not switch:
        return jsonify({"error": "Switch not found"}), 404

    db.session.delete(switch)
    db.session.commit()
    return '', 204

@switches_bp.route('/switches/<int:switch_id>', methods=['GET'])
def get_switch(switch_id):
    """Get a switch by id, including default action. Returns 200 or 404."""
    switch = Switch.query.get(switch_id)
    if not switch:
        return jsonify({"error": "Switch not found"}), 404

    # Fetch the associated default action
    default_action = None
    if switch.default_action:
        default_action = {
            "type": switch.default_action.type,
            "name": switch.default_action.name,
            "description": switch.default_action.description,
            "size": switch.default_action.size,
            "notes": switch.default_action.notes,
            "reference_type": switch.default_action.reference_type,
            "element_type": switch.default_action.element_type,
            "reference_scope": switch.default_action.reference_scope,
            "until_condition": switch.default_action.until_condition
        }

    return jsonify({
        "id": switch.id,
        "name": switch.name,
        "object_id": switch.object_id,
        "default_action": default_action,
        "until_condition": switch.until_condition
    }), 200

@switches_bp.route('/switches/<int:switch_id>/dependencies', methods=['GET'])
def get_switch_dependencies(switch_id):
    """List dependencies for a switch. Returns 200."""
    deps = Dependency.query.filter_by(switch_id=switch_id).all()
    return jsonify([{
        "id": dep.id,
        "name": dep.name,
        "type": dep.type,
        "size": dep.size,
        "reference_type": dep.reference_type,
        "reference_scope": dep.reference_scope
    } for dep in deps]), 200

@switches_bp.route('/switches/<int:switch_id>/dependencies', methods=['POST'])
def add_switch_dependency(switch_id):
    """Add a dependency to a switch. Returns 201 or 404/400 on errors."""
    switch = Switch.query.get(switch_id)
    if not switch:
        return jsonify({"error": "Switch not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_switch_dependency_data(data)
    if error_response:
        return jsonify(error_response), error_code

    dep = Dependency(
        switch_id=switch_id,
        name=data["name"],
        type=data["type"],
        size=data.get("size"),
        reference_type=data.get("reference_type"),
        reference_scope=data.get("reference_scope")
    )
    db.session.add(dep)
    db.session.commit()
    return jsonify({"message": "Switch dependency added", "id": dep.id}), 201

@switches_bp.route('/switch-dependencies/<int:dep_id>', methods=['DELETE'])
def delete_switch_dependency(dep_id):
    """Delete a dependency by id. Returns 204 or 404."""
    dep = Dependency.query.get(dep_id)
    if not dep:
        return jsonify({"error": "Dependency not found"}), 404
    db.session.delete(dep)
    db.session.commit()
    return '', 204

@switches_bp.route('/switches/<int:switch_id>/options', methods=['GET'])
def get_switch_options(switch_id):
    """List options for a switch. Returns 200."""
    opts = SwitchOption.query.filter_by(switch_id=switch_id).all()
    return jsonify([{
        "id": opt.id,
        "value": opt.value,
        "action_name": opt.action_name,
        "action_description": opt.action_description,
        "action_type": opt.action_type,
        "action_size": opt.action_size,
        "action_notes": opt.action_notes,
        "reference_type": opt.reference_type,
        "element_type": opt.element_type,
        "reference_scope": opt.reference_scope,
        "until_condition": opt.until_condition
    } for opt in opts]), 200

@switches_bp.route('/switches/<int:switch_id>/options', methods=['POST'])
def add_switch_option(switch_id):
    """Add an option to a switch. Returns 201."""
    data = request.get_json()
    option = SwitchOption(
        switch_id=switch_id,
        value=data["value"],
        action_name=data["action_name"],
        action_description=data.get("action_description"),
        action_type=data["action_type"],
        action_size=data.get("action_size"),
        action_notes=data.get("action_notes"),
        reference_type=data.get("reference_type"),
        element_type=data.get("element_type"),
        reference_scope=data.get("reference_scope"),
        until_condition=data.get("until_condition")
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"message": "Switch option added", "id": option.id}), 201

@switches_bp.route('/switch-options/<int:option_id>', methods=['DELETE'])
def delete_switch_option(option_id):
    """Delete a switch option by id. Returns 204 or 404."""
    option = SwitchOption.query.get(option_id)
    if not option:
        return jsonify({"error": "Switch option not found"}), 404
    db.session.delete(option)
    db.session.commit()
    return '', 204

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches', methods=['GET'])
def get_switches_for_object_scoped(parser_name, object_id):
    """List switches for an object within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    switches = Switch.query.filter_by(object_id=object_id).all()
    return jsonify([{
        "id": sw.id,
        "name": sw.name,
        "default_action": sw.default_action.as_dict() if sw.default_action else None,
        "until_condition": sw.until_condition
    } for sw in switches]), 200

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches', methods=['POST'])
def create_switch_scoped(parser_name, object_id):
    """Create a switch within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404
    
    # Verify object belongs to this parser
    if obj.configuration_id != config.id:
        return jsonify({"error": "Object does not belong to this parser"}), 403
    
    data = request.get_json()
    new_switch = Switch(
        name=data["name"],
        object_id=object_id,
        until_condition=data.get("until_condition")
    )
    db.session.add(new_switch)
    db.session.commit()

    # Handle default action if provided
    default_action_data = data.get("default_action")
    if default_action_data:
        default_action = SwitchDefaultAction(
            switch_id=new_switch.id,
            type=default_action_data["type"],
            name=default_action_data["name"],
            description=default_action_data.get("description"),
            size=default_action_data.get("size"),
            notes=default_action_data.get("notes"),
            reference_type=default_action_data.get("reference_type"),
            element_type=default_action_data.get("element_type"),
            reference_scope=default_action_data.get("reference_scope"),
            until_condition=default_action_data.get("until_condition")
        )
        db.session.add(default_action)
        db.session.commit()

    return jsonify({"message": "Switch created", "id": new_switch.id}), 201

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches/<int:switch_id>/dependencies', methods=['GET'])
def get_switch_dependencies_scoped(parser_name, object_id, switch_id):
    """List switch dependencies within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj or obj.configuration_id != config.id:
        return jsonify({"error": "Object not found or does not belong to this parser"}), 403
    
    switch = Switch.query.get(switch_id)
    if not switch or switch.object_id != object_id:
        return jsonify({"error": "Switch not found or does not belong to this object"}), 403
    
    deps = Dependency.query.filter_by(switch_id=switch_id).all()
    return jsonify([{
        "id": dep.id,
        "name": dep.name,
        "type": dep.type,
        "size": dep.size,
        "reference_type": dep.reference_type,
        "reference_scope": dep.reference_scope
    } for dep in deps]), 200

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches/<int:switch_id>/dependencies', methods=['POST'])
def add_switch_dependency_scoped(parser_name, object_id, switch_id):
    """Add a dependency to a switch within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj or obj.configuration_id != config.id:
        return jsonify({"error": "Object not found or does not belong to this parser"}), 403
    
    switch = Switch.query.get(switch_id)
    if not switch or switch.object_id != object_id:
        return jsonify({"error": "Switch not found or does not belong to this object"}), 403
    
    data = request.get_json()
    error_response, error_code = validate_switch_dependency_data(data)
    if error_response:
        return jsonify(error_response), error_code

    dep = Dependency(
        switch_id=switch_id,
        name=data["name"],
        type=data["type"],
        size=data.get("size"),
        reference_type=data.get("reference_type"),
        reference_scope=data.get("reference_scope")
    )
    db.session.add(dep)
    db.session.commit()
    return jsonify({"message": "Switch dependency added", "id": dep.id}), 201

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches/<int:switch_id>/options', methods=['GET'])
def get_switch_options_scoped(parser_name, object_id, switch_id):
    """List switch options within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj or obj.configuration_id != config.id:
        return jsonify({"error": "Object not found or does not belong to this parser"}), 403
    
    switch = Switch.query.get(switch_id)
    if not switch or switch.object_id != object_id:
        return jsonify({"error": "Switch not found or does not belong to this object"}), 403
    
    opts = SwitchOption.query.filter_by(switch_id=switch_id).all()
    return jsonify([{
        "id": opt.id,
        "value": opt.value,
        "action_name": opt.action_name,
        "action_description": opt.action_description,
        "action_type": opt.action_type,
        "action_size": opt.action_size,
        "action_notes": opt.action_notes,
        "reference_type": opt.reference_type,
        "element_type": opt.element_type,
        "reference_scope": opt.reference_scope,
        "until_condition": opt.until_condition
    } for opt in opts]), 200

@switches_bp.route('/configurations/<string:parser_name>/objects/<int:object_id>/switches/<int:switch_id>/options', methods=['POST'])
def add_switch_option_scoped(parser_name, object_id, switch_id):
    """Add a switch option within a configuration context."""
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404
    
    obj = Object.query.get(object_id)
    if not obj or obj.configuration_id != config.id:
        return jsonify({"error": "Object not found or does not belong to this parser"}), 403
    
    switch = Switch.query.get(switch_id)
    if not switch or switch.object_id != object_id:
        return jsonify({"error": "Switch not found or does not belong to this object"}), 403
    
    data = request.get_json()
    option = SwitchOption(
        switch_id=switch_id,
        value=data["value"],
        action_name=data["action_name"],
        action_description=data.get("action_description"),
        action_type=data["action_type"],
        action_size=data.get("action_size"),
        action_notes=data.get("action_notes"),
        reference_type=data.get("reference_type"),
        element_type=data.get("element_type"),
        reference_scope=data.get("reference_scope"),
        until_condition=data.get("until_condition")
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"message": "Switch option added", "id": option.id}), 201
