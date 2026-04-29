from typing import List, Optional

from models import (
    Parser,
    Configuration,
    Enum,
    EnumValue,
    PortTuple,
    Scope,
    UserType,
    Copyright,
    Object,
    Bitfield,
    Switch,
    SwitchOption,
    SwitchAction,
    ObjectField,
    Input,
    ConditionalField,
    ConditionalTuple,
    UntilConditional,
    Dependency,
)


def _enum_value_number(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdecimal():
            return int(stripped)
    return value


def parser_docx_dict(parser: Parser) -> dict:
    object_ids = [obj.id for obj in Object.query.filter_by(parser_id=parser.id).all()]
    bitfield_ids = [bf.id for bf in Bitfield.query.filter_by(parser_id=parser.id).all()]
    enum_ids = [enum.id for enum in Enum.query.filter_by(parser_id=parser.id).all()]
    switch_ids = [sw.id for sw in Switch.query.filter_by(parser_id=parser.id).all()]

    return {
        "parser_name": parser.parser_name,
        "parser_id": parser.id,
        "configuration_id": parser.configuration_id,
        "object_ids": object_ids,
        "enum_ids": enum_ids,
        "switch_ids": switch_ids,
        "bitfield_ids": bitfield_ids,
    }


def configuration_docx_dict(config: Configuration) -> dict:
    copyright_id = None
    if config.copyright:
        copyright_id = config.copyright[0].id

    return {
        "configuration_id": config.id,
        "entry_point": config.entry_point,
        "uses_tcp": config.uses_tcp_ip,
        "uses_udp": config.uses_udp,
        "uses_layer_2": config.uses_layer_2,
        "ethernet_protocol_number": config.ethernet_protocol_number,
        "version": config.version,
        "short_description": config.short_description,
        "long_description": config.long_description,
        "conversion_file": config.conversion_file,
        "signature_file": config.signature_file,
        "gitignore": config.gitignore,
        "copyright_id": copyright_id,
        "user_type_ids": [ut.id for ut in config.user_types],
        "port_tuple_ids": [pt.id for pt in config.port_tuples],
    }


def copyright_docx_dict(entry: Copyright) -> dict:
    return {
        "copyright_id": entry.id,
        "copyright_holder_name": entry.copyright_holder_name,
        "copyright_contact_email": entry.copyright_contact_email,
        "license": entry.license,
        "configuration_id": entry.configuration_id,
    }


def port_tuple_docx_dict(pt: PortTuple) -> dict:
    return {
        "port_tuple_id": pt.id,
        "number": pt.port,
        "tcp_or_udp": pt.protocol,
        "configuration_id": pt.configuration_id,
    }


def scope_docx_dict(scope: Scope, include_id: bool = True) -> dict:
    data = {
        "name": scope.name,
        "configuration_id": scope.configuration_id,
    }
    if include_id:
        data["scope_id"] = scope.id
    return data


def user_type_docx_dict(user_type: UserType, include_id: bool = True) -> dict:
    data = {
        "type_name": user_type.type_name,
        "function_name": user_type.func_name,
        "return_type": user_type.return_type,
        "configuration_id": user_type.configuration_id,
    }
    if include_id:
        data["user_type_id"] = user_type.id
    return data


def enum_docx_dict(enum: Enum) -> dict:
    return {
        "enum_id": enum.id,
        "scope_id": enum.scope_id,
        "enum_name": enum.name,
        "enum_reference": enum.reference,
        "enum_notes": enum.note,
        "enum_size": enum.size,
        "enum_endianness": enum.endianness,
        "enum_value_ids": [val.id for val in enum.values],
    }


def enum_value_docx_dict(value: EnumValue) -> dict:
    return {
        "enum_value_id": value.id,
        "enum_value_name": value.field_name,
        "enum_value": _enum_value_number(value.field_value),
        "enum_log_value": value.log_value,
        "enum_value_note": value.field_note,
    }


def bitfield_docx_dict(bitfield: Bitfield, include_id: bool = True) -> dict:
    data = {
        "scope_id": bitfield.scope_id,
        "bitfield_name": bitfield.bitfield_name,
        "bitfield_reference": bitfield.bitfield_reference,
        "bitfield_note": bitfield.bitfield_note,
        "bitfield_size": bitfield.bitfield_size,
        "bitfield_endianness": bitfield.endianness,
        "bitfield_field_ids": [field.id for field in bitfield.fields],
    }
    if include_id:
        data["bitfield_id"] = bitfield.id
    return data


def bitfield_field_docx_dict(field, include_id: bool = True) -> dict:
    data = {
        "bitfield_field_name": field.field_name,
        "bitfield_field_description": field.field_description,
        "bitfield_field_note": field.field_note,
        "bitfield_field_type": field.field_type,
        "bitfield_field_reference_type": field.reference_type,
        "bitfield_field_starting_bit": field.starting_bit,
        "bitfield_field_ending_bit": field.ending_bit,
    }
    if include_id:
        data["bitfield_field_id"] = field.id
    return data


def object_docx_dict(obj: Object, include_id: bool = True) -> dict:
    data = {
        "scope_id": obj.scope_id,
        "object_name": obj.name,
        "object_reference": obj.reference,
        "object_note": obj.note,
        "log_independently": obj.log_independently,
        "log_with_parent": obj.log_with_parent,
        "object_field_ids": [field.id for field in obj.fields],
    }
    if include_id:
        data["object_id"] = obj.id
    return data


def object_field_docx_dict(field: ObjectField, include_id: bool = True) -> dict:
    data = {
        "object_field_offset": field.offset,
        "object_field_name": field.name,
        "object_field_description": field.description,
        "object_field_type": field.type,
        "object_field_size": field.size,
        "object_field_notes": field.notes,
        "object_field_reference_type": field.reference_type,
        "object_field_element_type": field.element_type,
        "object_field_reference_scope": field.reference_scope,
        "object_field_endianness": field.endianness,
        "input_ids": [inp.id for inp in getattr(field, "input_items", [])],
        "conditional_field_ids": [cond.id for cond in getattr(field, "conditional_fields", [])],
        "until_conditional_ids": [until.id for until in getattr(field, "until_conditionals", [])],
    }
    if include_id:
        data["object_field_id"] = field.id
    return data


def object_field_detail_docx_dict(field: ObjectField) -> dict:
    return {
        "object_field_id": field.id,
        "object_field_offset": field.offset,
        "object_field_name": field.name,
        "object_field_description": field.description,
        "object_field_type": field.type,
        "object_field_size": field.size,
        "object_field_notes": field.notes,
        "object_field_reference_type": field.reference_type,
        "object_field_element_type": field.element_type,
        "object_field_reference_scope": field.reference_scope,
        "object_field_endianness": field.endianness,
        "input_ids": [inp.id for inp in getattr(field, "input_items", [])],
        "conditional_field_ids": [cond.id for cond in getattr(field, "conditional_fields", [])],
        "until_conditional_ids": [until.id for until in getattr(field, "until_conditionals", [])],
    }


def input_docx_dict(inp: Input) -> dict:
    return {
        "input_id": inp.id,
        "source": inp.source,
        "is_additional": inp.is_additional,
        "minus": inp.minus,
    }


def until_conditional_docx_dict(entry: UntilConditional, include_id: bool = True) -> dict:
    data = {
        "condition_type": entry.condition_type,
        "indicator": entry.indicator,
        "minus": entry.minus,
    }
    if include_id:
        data["until_conditional_id"] = entry.id
    return data


def conditional_field_docx_dict(field: ConditionalField, include_id: bool = True) -> dict:
    data = {
        "conditional_and": field.conditional_and,
        "conditional_or": field.conditional_or,
        "conditional_tuple_ids": [t.id for t in field.conditional_tuples],
    }
    if include_id:
        data["conditional_field_id"] = field.id
    return data


def conditional_tuple_docx_dict(entry: ConditionalTuple, include_id: bool = True) -> dict:
    data = {
        "indicator": entry.indicator,
        "operator": entry.operator,
        "value": entry.value,
    }
    if include_id:
        data["conditional_tuple_id"] = entry.id
    return data


def switch_docx_dict(switch: Switch, include_id: bool = True) -> dict:
    data = {
        "scope_id": switch.scope_id,
        "switch_name": switch.name,
        "switch_option_ids": [opt.id for opt in switch.options],
        "default_action_id": switch.default_action_id,
    }
    if include_id:
        data["switch_id"] = switch.id
    return data


def switch_option_docx_dict(option: SwitchOption, include_id: bool = True) -> dict:
    data = {
        "switch_option_value": option.value,
        "action_id": option.action_id,
    }
    if include_id:
        data["switch_option_id"] = option.id
    return data


def switch_action_docx_dict(action: SwitchAction, include_id: bool = True) -> dict:
    data = {
        "switch_action_name": action.action_name,
        "switch_action_type": action.action_type,
        "switch_action_reference_type": action.reference_type,
        "switch_action_scope": action.scope,
        "switch_action_size": action.size,
        "switch_action_element_type": action.element_type,
        "switch_action_until_condition_type": action.until_condition_type,
        "switch_action_until_indicator": action.until_indicator,
        "switch_action_until_minus": action.until_minus,
        "input_ids": [inp.id for inp in getattr(action, "input_items", [])],
    }
    if include_id:
        data["switch_action_id"] = action.id
    return data


def dependency_docx_dict(entry: Dependency, include_id: bool = True) -> dict:
    data = {
        "name": entry.name,
        "type": entry.type,
        "size": entry.size,
        "reference_type": entry.reference_type,
        "scope": entry.scope,
        "description": entry.description,
        "notes": entry.notes,
        "endianness": entry.endianness,
        "object_ids": [obj.id for obj in entry.objects],
        "switch_ids": [switch.id for switch in entry.switches],
    }
    if include_id:
        data["dependency_id"] = entry.id
    return data


def impacted_parsers_for_configuration_id(configuration_id: Optional[int]) -> List[str]:
    if configuration_id is None:
        return []
    parsers = Parser.query.filter_by(configuration_id=configuration_id).all()
    return [parser.parser_name for parser in parsers]


def impacted_parsers_for_parser_id(parser_id: Optional[int]) -> List[str]:
    if parser_id is None:
        return []
    parser = Parser.query.get(parser_id)
    return [parser.parser_name] if parser else []


def impacted_configurations(configuration_ids: List[Optional[int]]) -> List[int]:
    return sorted({configuration_id for configuration_id in configuration_ids if configuration_id is not None})
