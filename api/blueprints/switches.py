from flask import Blueprint, jsonify, request

from models import db, Dependency, Parser, Switch, SwitchOption, SwitchAction, Input
from scope_utils import resolve_scope_id
from serializers import (
    switch_docx_dict,
    switch_option_docx_dict,
    switch_action_docx_dict,
    input_docx_dict,
    impacted_parsers_for_parser_id,
)
from validators import (
    validate_switch_data,
    validate_switch_option_data,
    validate_switch_action_data,
    validate_dependency_data,
)

switches_bp = Blueprint('switches', __name__)


def _get_parser(parser_id: int):
    parser = Parser.query.get(parser_id)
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
        return jsonify({"error": "switch_option_ids must be a list"}), 400

    options = SwitchOption.query.filter(SwitchOption.id.in_(option_ids)).all() if option_ids else []
    if len(options) != len(option_ids):
        return jsonify({"error": "One or more switch_option_ids not found"}), 404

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


@switches_bp.route('/parsers/<int:parser_id>/switches', methods=['GET'])
def get_switches_for_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    switches = Switch.query.filter_by(parser_id=parser.id).all()
    return jsonify({
        "num_switches": len(switches),
        "switches": [switch_docx_dict(sw) for sw in switches],
    }), 200


@switches_bp.route('/parsers/<int:parser_id>/switches', methods=['POST'])
def add_switch_to_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    scope_id, scope_error = resolve_scope_id(data.get("scope_id"), parser=parser)
    if scope_error:
        return scope_error

    switch = Switch(name=data.get("switch_name"), parser_id=parser.id, scope_id=scope_id)
    if "default_action_id" in data and data.get("default_action_id") is not None:
        action, error = _get_action(data.get("default_action_id"))
        if error:
            return error
        switch.default_action_id = action.id
    db.session.add(switch)
    db.session.flush()

    apply_error = _apply_switch_options(switch, data.get("switch_option_ids"))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"switch_id": switch.id}), 201


@switches_bp.route('/parsers/<int:parser_id>/switches', methods=['PUT'])
def associate_switch_with_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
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


@switches_bp.route('/parsers/<int:parser_id>/switches', methods=['DELETE'])
def disassociate_switch_from_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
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
        "num_switches": len(switches),
        "switches": [switch_docx_dict(sw) for sw in switches],
    }), 200


@switches_bp.route('/switches', methods=['POST'])
def add_switch():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    scope_id, scope_error = resolve_scope_id(data.get("scope_id"))
    if scope_error:
        return scope_error

    switch = Switch(name=data.get("switch_name"), scope_id=scope_id)
    if "default_action_id" in data and data.get("default_action_id") is not None:
        action, error = _get_action(data.get("default_action_id"))
        if error:
            return error
        switch.default_action_id = action.id
    db.session.add(switch)
    db.session.flush()

    apply_error = _apply_switch_options(switch, data.get("switch_option_ids"))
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

    return jsonify(switch_docx_dict(switch, include_id=True)), 200


@switches_bp.route('/switches/<int:switch_id>', methods=['PUT'])
def update_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    error_response, error_code = validate_switch_data(data, require_fields=False)
    if error_response:
        return jsonify(error_response), error_code

    if "switch_name" in data:
        switch.name = data.get("switch_name")
    if "scope_id" in data:
        scope_id, scope_error = resolve_scope_id(data.get("scope_id"), parser=switch.parser)
        if scope_error:
            return scope_error
        switch.scope_id = scope_id
    if "default_action_id" in data:
        if data.get("default_action_id") is not None:
            action, error = _get_action(data.get("default_action_id"))
            if error:
                return error
            switch.default_action_id = action.id
        else:
            switch.default_action_id = None

    apply_error = _apply_switch_options(switch, data.get("switch_option_ids"))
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

    db.session.delete(switch)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted_parsers}), 200


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['GET'])
def list_switch_options_for_switch(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    options = SwitchOption.query.filter_by(switch_id=switch.id).order_by(SwitchOption.id).all()
    return jsonify({
        "num_switch_options": len(options),
        "switch_options": [switch_option_docx_dict(opt) for opt in options],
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

    action_id = data.get("action_id")
    action, error = _get_action(action_id)
    if error:
        return error

    option = SwitchOption(
        switch_id=switch.id,
        value=data.get("switch_option_value"),
        action_id=action.id,
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"switch_option_id": option.id}), 201


@switches_bp.route('/switches/<int:switch_id>/switch_options', methods=['PUT'])
def associate_switch_option(switch_id: int):
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    option_id = data.get("switch_option_id")
    if option_id is None:
        return jsonify({"error": "switch_option_id is required"}), 400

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
    option_id = data.get("switch_option_id")
    if option_id is None:
        return jsonify({"error": "switch_option_id is required"}), 400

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
        "num_switch_options": len(options),
        "switch_options": [switch_option_docx_dict(opt) for opt in options],
    }), 200


@switches_bp.route('/switch_options', methods=['POST'])
def add_switch_option():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_option_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action_id = data.get("action_id")
    action, error = _get_action(action_id)
    if error:
        return error

    option = SwitchOption(
        value=data.get("switch_option_value"),
        action_id=action.id,
    )
    db.session.add(option)
    db.session.commit()
    return jsonify({"switch_option_id": option.id}), 201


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
    error_response, error_code = validate_switch_option_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action, error = _get_action(data.get("action_id"))
    if error:
        return error

    option.value = data.get("switch_option_value")
    option.action_id = action.id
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
    return jsonify({"impacted_switch_ids": impacted_switches}), 200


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
        "num_switch_actions": len(actions),
        "switch_actions": [switch_action_docx_dict(action) for action in actions],
    }), 200


@switches_bp.route('/switch_actions', methods=['POST'])
def add_switch_action():
    data = request.get_json() or {}
    error_response, error_code = validate_switch_action_data(data, require_fields=True)
    if error_response:
        return jsonify(error_response), error_code

    action = SwitchAction(
        action_name=data.get("switch_action_name"),
        action_type=data.get("switch_action_type"),
        reference_type=data.get("switch_action_reference_type"),
        scope=data.get("switch_action_scope"),
        size=data.get("switch_action_size"),
        element_type=data.get("switch_action_element_type"),
        until_condition_type=data.get("switch_action_until_condition_type"),
        until_indicator=data.get("switch_action_until_indicator"),
        until_minus=data.get("switch_action_until_minus"),
    )
    db.session.add(action)
    db.session.commit()
    return jsonify({"switch_action_id": action.id}), 201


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

    if "switch_action_name" in data:
        action.action_name = data.get("switch_action_name")
    if "switch_action_type" in data:
        action.action_type = data.get("switch_action_type")
    if "switch_action_reference_type" in data:
        action.reference_type = data.get("switch_action_reference_type")
    if "switch_action_scope" in data:
        action.scope = data.get("switch_action_scope")
    if "switch_action_size" in data:
        action.size = data.get("switch_action_size")
    if "switch_action_element_type" in data:
        action.element_type = data.get("switch_action_element_type")
    if "switch_action_until_condition_type" in data:
        action.until_condition_type = data.get("switch_action_until_condition_type")
    if "switch_action_until_indicator" in data:
        action.until_indicator = data.get("switch_action_until_indicator")
    if "switch_action_until_minus" in data:
        action.until_minus = data.get("switch_action_until_minus")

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
    return jsonify({"impacted_switch_option_ids": impacted_options}), 200


@switches_bp.route('/switch_actions/<int:action_id>/inputs', methods=['GET'])
def list_inputs_for_action(action_id: int):
    """List inputs attached to a switch action."""
    action, error = _get_action(action_id)
    if error:
        return error

    inputs = Input.query.filter_by(switch_action_id=action_id).order_by(Input.id).all()
    return jsonify({
        "num_inputs": len(inputs),
        "inputs": [input_docx_dict(inp) for inp in inputs],
    }), 200


@switches_bp.route('/switch_actions/<int:action_id>/inputs', methods=['POST'])
def add_input_to_action(action_id: int):
    """Attach a new input to a switch action."""
    action, error = _get_action(action_id)
    if error:
        return error

    data = request.get_json() or {}
    if "source" not in data:
        return jsonify({"error": "source is required"}), 400
    if not isinstance(data.get("source"), str):
        return jsonify({"error": "source must be a string"}), 400
    if "is_additional" in data and not isinstance(data.get("is_additional"), bool):
        return jsonify({"error": "is_additional must be a boolean"}), 400
    if "minus" in data and data.get("minus") is not None and not isinstance(data.get("minus"), int):
        return jsonify({"error": "minus must be an integer"}), 400

    new_input = Input(
        source=data.get("source"),
        is_additional=data.get("is_additional", False),
        minus=data.get("minus"),
        switch_action_id=action_id,
    )
    db.session.add(new_input)
    db.session.commit()
    return jsonify({"input_id": new_input.id}), 201


@switches_bp.route('/switch_actions/<int:action_id>/inputs', methods=['DELETE'])
def disassociate_input_from_action(action_id: int):
    """Detach an input from a switch action."""
    action, error = _get_action(action_id)
    if error:
        return error

    data = request.get_json() or {}
    input_id = data.get("input_id")
    if input_id is None:
        return jsonify({"error": "input_id is required"}), 400

    inp = Input.query.get(input_id)
    if not inp:
        return jsonify({"error": "Input not found"}), 404

    if inp.switch_action_id != action_id:
        return jsonify({"error": "Input not associated with this switch action"}), 404

    inp.switch_action_id = None
    db.session.commit()
    return '', 204


# Map the UI's "bits" terminology to the backend's internal "bitfield" type.
_ACTION_TYPE_MAP = {"bits": "bitfield"}


def _coerce_action_type(raw):
    if raw is None:
        return None
    return _ACTION_TYPE_MAP.get(raw, raw)


def _build_switch_action(action_data: dict) -> SwitchAction:
    """Materialize a SwitchFormOption.action or default_action payload as a
    SwitchAction row (with its inputs). Caller is responsible for committing.
    """
    until_condition_type = action_data.get("switch_action_until_condition_type") or action_data.get("until_condition_type")
    until_indicator = action_data.get("switch_action_until_indicator") or action_data.get("until_indicator")
    until_minus = action_data.get("switch_action_until_minus") if "switch_action_until_minus" in action_data else action_data.get("until_minus")

    action = SwitchAction(
        action_name=action_data.get("switch_action_name") or action_data.get("action_name"),
        action_type=_coerce_action_type(
            action_data.get("switch_action_type") or action_data.get("action_type")
        ),
        reference_type=action_data.get("switch_action_reference_type") or action_data.get("reference_type"),
        scope=action_data.get("switch_action_scope") or action_data.get("reference_scope") or action_data.get("scope"),
        size=action_data.get("switch_action_size") if "switch_action_size" in action_data else action_data.get("action_size"),
        element_type=_coerce_action_type(
            action_data.get("switch_action_element_type") or action_data.get("element_type")
        ),
        until_condition_type=until_condition_type,
        until_indicator=until_indicator,
        until_minus=until_minus,
    )
    db.session.add(action)
    db.session.flush()

    for inp in action_data.get("inputs", []) or []:
        src = (inp.get("source") or "").strip()
        if not src:
            continue
        db.session.add(Input(
            source=src,
            is_additional=bool(inp.get("is_additional", False)),
            minus=inp.get("minus"),
            switch_action_id=action.id,
        ))
    return action


@switches_bp.route('/switches/<int:switch_id>/upsert-tree', methods=['POST'])
def upsert_switch_tree(switch_id: int):
    """Atomically replace a switch's children (options + actions + dependencies
    + default action) from a single payload. The entire operation runs inside
    one SQLAlchemy transaction so a failure mid-rebuild cannot leave the switch
    in a partially-gutted state.

    Request body matches the frontend SwitchFormResult shape:
        {
          "switch_name": str,
          "selected_enum_name": str | null,
          "selected_dependency_name": str | null,
          "additional_dependencies": [DependencyCreatePayload],
          "options": [{switch_option_value, action_name, action_type, ...,
                       reference_type?, reference_scope?, action_size?,
                       element_type?, inputs?: [{source, is_additional, minus?}]}],
          "default_action": {action_name, action_type, ...} | null
        }
    """
    switch, error = _get_switch(switch_id)
    if error:
        return error

    data = request.get_json() or {}
    switch_name = data.get("switch_name")
    if not switch_name or not isinstance(switch_name, str):
        return jsonify({"error": "switch_name is required"}), 400

    # Validate embedded dependency payloads before any DB mutation so a malformed
    # entry can't leave the switch half-rebuilt.
    for idx, dep_data in enumerate(data.get("additional_dependencies", []) or []):
        error_response, error_code = validate_dependency_data(dep_data, require_fields=True)
        if error_response:
            error_response = dict(error_response)
            error_response["error"] = f"additional_dependencies[{idx}]: {error_response['error']}"
            return jsonify(error_response), error_code

    try:
        # Null the default action first so deleting it below doesn't violate the FK.
        # Capture the prior id so the old SwitchAction row (and its cascaded Inputs)
        # gets deleted rather than orphaned.
        switch.name = switch_name
        old_default_action_id = switch.default_action_id
        switch.default_action_id = None
        db.session.flush()

        # Clear existing children.
        old_option_ids = [opt.id for opt in switch.options]
        action_ids_to_delete = {opt.action_id for opt in switch.options if opt.action_id is not None}
        if old_default_action_id is not None:
            action_ids_to_delete.add(old_default_action_id)
        for opt in list(switch.options):
            db.session.delete(opt)
        for aid in action_ids_to_delete:
            action = SwitchAction.query.get(aid)
            if action is not None:
                db.session.delete(action)
        for dep in list(switch.dependencies):
            switch.dependencies.remove(dep)
        db.session.flush()

        # Build new options + actions.
        for opt_data in data.get("options", []) or []:
            action_payload = {
                "action_name": opt_data.get("action_name"),
                "action_type": opt_data.get("action_type"),
                "reference_type": opt_data.get("reference_type"),
                "reference_scope": opt_data.get("reference_scope"),
                "action_size": opt_data.get("action_size"),
                "element_type": opt_data.get("element_type"),
                "inputs": opt_data.get("inputs", []),
            }
            # Default scope when a reference is named but no scope given —
            # mirrors the frontend's prior per-call default of 'general'.
            if action_payload["reference_type"] and not action_payload["reference_scope"]:
                action_payload["reference_scope"] = "general"
            action = _build_switch_action(action_payload)
            option = SwitchOption(
                switch_id=switch.id,
                value=str(opt_data.get("switch_option_value") or ""),
                action_id=action.id,
            )
            db.session.add(option)

        # Build new default action.
        if data.get("default_action"):
            da_data = dict(data["default_action"])
            if da_data.get("reference_type") and not da_data.get("reference_scope"):
                da_data["reference_scope"] = "general"
            da_data["inputs"] = da_data.get("inputs", [])
            default_action = _build_switch_action(da_data)
            switch.default_action_id = default_action.id

        # Materialize dependencies.
        selected_enum_name = data.get("selected_enum_name")
        if selected_enum_name:
            dep = Dependency(
                name=data.get("selected_dependency_name") or selected_enum_name,
                type="enum",
                reference_type=selected_enum_name,
                scope="general",
            )
            db.session.add(dep)
            db.session.flush()
            switch.dependencies.append(dep)

        for dep_data in data.get("additional_dependencies", []) or []:
            dep = Dependency(
                name=dep_data.get("name"),
                type=dep_data.get("type"),
                size=dep_data.get("size"),
                reference_type=dep_data.get("reference_type"),
                scope=dep_data.get("scope"),
            )
            db.session.add(dep)
            db.session.flush()
            switch.dependencies.append(dep)

        db.session.commit()
    except Exception as exc:  # noqa: BLE001
        db.session.rollback()
        return jsonify({"error": f"switch upsert failed: {exc}"}), 500

    return jsonify({
        "switch_id": switch.id,
        "switch_name": switch.name,
        "option_count": len(switch.options),
        "dependency_count": len(switch.dependencies),
        "default_action_id": switch.default_action_id,
    }), 200
