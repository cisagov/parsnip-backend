from flask import Blueprint, jsonify, request

from models import db, Parser, Switch, SwitchOption, SwitchAction, Dependency
from serializers import (
    switch_docx_dict,
    switch_option_docx_dict,
    switch_action_docx_dict,
    impacted_parsers_for_parser_id,
)
from validators import (
    validate_switch_data,
    validate_switch_option_data,
    validate_switch_action_data,
)

switches_bp = Blueprint('switches', __name__)


def _get_parser(parser_name: str):
    parser = Parser.query.filter_by(parser_name=parser_name).first()
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _get_switch(switch_id: int):
    switch = Switch.query.get(switch_id)
    if not switch:
        return None, (jsonify({"error": "Switch not found"}), 404)
    return switch, None


def _get_option(option_id: int):
    option = SwitchOption.query.get(option_id)
    if not option:
        return None, (jsonify({"error": "Switch option not found"}), 404)
    return option, None


def _get_action(action_id: int):
    action = SwitchAction.query.get(action_id)
    if not action:
        return None, (jsonify({"error": "Switch action not found"}), 404)
    return action, None


def _apply_switch_options(switch: Switch, option_ids):
    if option_ids is None:
        return None

    if not isinstance(option_ids, list):
        return jsonify({"error": "switch_options must be a list"}), 400

    options = SwitchOption.query.filter(SwitchOption.id.in_(option_ids)).all() if option_ids else []
    if len(options) != len(option_ids):
        return jsonify({"error": "One or more switch_options not found"}), 404

    if option_ids:
        SwitchOption.query.filter(
            SwitchOption.switch_id == switch.id,
            ~SwitchOption.id.in_(option_ids),
        ).update({"switch_id": None}, synchronize_session=False)
    else:
        SwitchOption.query.filter(SwitchOption.switch_id == switch.id).update(
            {"switch_id": None}, synchronize_session=False
        )

    for opt in options:
        opt.switch_id = switch.id

    return None


@switches_bp.route('/parsers/<string:parser_name>/switches', methods=['GET'])
def get_switches_for_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    switches = Switch.query.filter_by(parser_id=parser.id).all()
    return jsonify({
        "number_of_switches": len(switches),
        "switches": [switch_docx_dict(sw) for sw in switches],
    }), 200


@switches_bp.route('/parsers/<string:parser_name>/switches', methods=['POST'])
def add_switch_to_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    switch = Switch(name=data.get("name"), parser_id=parser.id)
    db.session.add(switch)
    db.session.flush()

    apply_error = _apply_switch_options(switch, data.get("switch_options"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"switch_id": switch.id}), 201


@switches_bp.route('/parsers/<string:parser_name>/switches', methods=['PUT'])
def associate_switch_with_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    switch_id = data.get("switch_id")
    if switch_id is None:
        return jsonify({"error": "switch_id is required"}), 400

    switch, error = _get_switch(switch_id)
    if error:
        return error

    switch.parser_id = parser.id
    db.session.commit()
    return '', 204


@switches_bp.route('/parsers/<string:parser_name>/switches', methods=['DELETE'])
def disassociate_switch_from_parser(parser_name: str):
    parser, error = _get_parser(parser_name)
    if error:
        return error

    data = request.get_json() or {}
    switch_id = data.get("switch_id")
    if switch_id is None:
        return jsonify({"error": "switch_id is required"}), 400

    switch, error = _get_switch(switch_id)
    if error:
        return error

    if switch.parser_id != parser.id:
        return jsonify({"error": "Switch does not belong to this parser"}), 404

    switch.parser_id = None
    db.session.commit()
    return '', 204


@switches_bp.route('/switches', methods=['GET'])
def list_switches():
    switches = Switch.query.all()
    return jsonify({
        "number_of_switches": len(switches),
        "switches": [switch_docx_dict(sw) for sw in switches],
    }), 200


@switches_bp.route('/switches', methods=['POST'])
def add_switch():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    switch = Switch(name=data.get("name"))
    db.session.add(switch)
    db.session.flush()

    apply_error = _apply_switch_options(switch, data.get("switch_options"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"switch_id": switch.id}), 201


@switches_bp.route('/switches/<int:switch_id>', methods=['GET'])
def get_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    return jsonify(switch_docx_dict(switch, include_id=False)), 200


@switches_bp.route('/switches/<int:switch_id>', methods=['PUT'])
def update_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    if "name" in data:
        switch.name = data.get("name")

    apply_error = _apply_switch_options(switch, data.get("switch_options"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return '', 204


@switches_bp.route('/switches/<int:switch_id>', methods=['DELETE'])
def delete_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    impacted_parsers = impacted_parsers_for_parser_id(switch.parser_id)

    # Disassociate options to avoid FK constraints and keep options as core resources.
    SwitchOption.query.filter(SwitchOption.switch_id == switch.id).update(
        {"switch_id": None}, synchronize_session=False
    )
    Dependency.query.filter(Dependency.switch_id == switch.id).update(
        {"switch_id": None}, synchronize_session=False
    )

    db.session.delete(switch)
    db.session.commit()
    return jsonify({"impacted_parsers": impacted_parsers}), 200


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['GET'])
def list_switch_options_for_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    options = SwitchOption.query.filter_by(switch_id=switch.id).all()
    return jsonify({
        "number_of_switch_options": len(options),
        "options": [switch_option_docx_dict(opt) for opt in options],
    }), 200


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['POST'])
def add_switch_option_to_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_option_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action_id = data.get("action") if "action" in data else data.get("action_id")
    action, error = _get_action(action_id)
    if error:
        return error

    option = SwitchOption(
        switch_id=switch.id,
        value=data.get("value"),
        action_id=action.id,
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"option_id": option.id}), 201


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['PUT'])
def associate_switch_option(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    option_id = data.get("option_id")
    if option_id is None:
        return jsonify({"error": "option_id is required"}), 400

    option, error = _get_option(option_id)
    if error:
        return error

    option.switch_id = switch.id
    db.session.commit()
    return '', 204


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['DELETE'])
def disassociate_switch_option(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    option_id = data.get("option_id")
    if option_id is None:
        return jsonify({"error": "option_id is required"}), 400

    option, error = _get_option(option_id)
    if error:
        return error

    if option.switch_id != switch.id:
        return jsonify({"error": "Switch option not associated with this switch"}), 404

    option.switch_id = None
    db.session.commit()
    return '', 204


@switches_bp.route('/switch_options', methods=['GET'])
def list_switch_options():
    options = SwitchOption.query.all()
    return jsonify({
        "number_of_switch_options": len(options),
        "options": [switch_option_docx_dict(opt) for opt in options],
    }), 200


@switches_bp.route('/switch_options', methods=['POST'])
def add_switch_option():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_option_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action_id = data.get("action") if "action" in data else data.get("action_id")
    action, error = _get_action(action_id)
    if error:
        return error

    option = SwitchOption(
        value=data.get("value"),
        action_id=action.id,
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"option_id": option.id}), 201


@switches_bp.route('/switch_options/<int:option_id>', methods=['GET'])
def get_switch_option(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    return jsonify(switch_option_docx_dict(option)), 200


@switches_bp.route('/switch_options/<int:option_id>', methods=['PUT'])
def update_switch_option(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_option_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    if "action" in data or "action_id" in data:
        action_id = data.get("action") if "action" in data else data.get("action_id")
        action, error = _get_action(action_id)
        if error:
            return error
        option.action_id = action.id

    if "value" in data:
        option.value = data.get("value")
    db.session.commit()
    return '', 204


@switches_bp.route('/switch_options/<int:option_id>', methods=['DELETE'])
def delete_switch_option(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    impacted_switches = []
    if option.switch_id is not None:
        impacted_switches = [option.switch_id]

    db.session.delete(option)
    db.session.commit()
    return jsonify({"impacted_switches": impacted_switches}), 200


@switches_bp.route('/switch_options/<int:option_id>/switch_action', methods=['GET'])
def get_switch_option_action(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    if option.action_id is None:
        return jsonify({"error": "Switch action not associated"}), 404

    action, error = _get_action(option.action_id)
    if error:
        return error

    return jsonify(switch_action_docx_dict(action)), 200


@switches_bp.route('/switch_options/<int:option_id>/switch_action', methods=['PUT'])
def associate_action_to_option(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    data = request.get_json() or {}
    action_id = data.get("action_id")
    if action_id is None:
        return jsonify({"error": "action_id is required"}), 400

    action, error = _get_action(action_id)
    if error:
        return error

    option.action_id = action.id
    db.session.commit()
    return '', 204


@switches_bp.route('/switch_options/<int:option_id>/switch_action', methods=['DELETE'])
def disassociate_action_from_option(option_id: int):
    option, error = _get_option(option_id)
    if error:
        return error

    data = request.get_json() or {}
    action_id = data.get("action_id")
    if action_id is None:
        return jsonify({"error": "action_id is required"}), 400

    if option.action_id != action_id:
        return jsonify({"error": "Switch action not associated with this option"}), 404

    option.action_id = None
    db.session.commit()
    return '', 204


@switches_bp.route('/switch_actions', methods=['GET'])
def list_switch_actions():
    actions = SwitchAction.query.all()
    return jsonify({
        "number_of_switch_action": len(actions),
        "switch_action": [switch_action_docx_dict(action) for action in actions],
    }), 200


@switches_bp.route('/switch_actions', methods=['POST'])
def add_switch_action():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_action_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action = SwitchAction(
        action_name=data.get("action_name"),
        action_type=data.get("action_type"),
        reference_type=data.get("reference_type"),
        scope=data.get("scope"),
    )
    db.session.add(action)
    db.session.commit()
    return jsonify({"action_id": action.id}), 201


@switches_bp.route('/switch_actions/<int:action_id>', methods=['GET'])
def get_switch_action(action_id: int):
    action, error = _get_action(action_id)
    if error:
        return error

    return jsonify(switch_action_docx_dict(action)), 200


@switches_bp.route('/switch_actions/<int:action_id>', methods=['PUT'])
def update_switch_action(action_id: int):
    action, error = _get_action(action_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_action_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    if "action_name" in data:
        action.action_name = data.get("action_name")
    if "action_type" in data:
        action.action_type = data.get("action_type")
    if "reference_type" in data:
        action.reference_type = data.get("reference_type")
    if "scope" in data:
        action.scope = data.get("scope")

    db.session.commit()
    return '', 204


@switches_bp.route('/switch_actions/<int:action_id>', methods=['DELETE'])
def delete_switch_action(action_id: int):
    action, error = _get_action(action_id)
    if error:
        return error

    impacted_options = [opt.id for opt in SwitchOption.query.filter_by(action_id=action.id).all()]
    if impacted_options:
        SwitchOption.query.filter(SwitchOption.action_id == action.id).update(
            {"action_id": None}, synchronize_session=False
        )

    db.session.delete(action)
    db.session.commit()
    return jsonify({"impacted_options": impacted_options}), 200
