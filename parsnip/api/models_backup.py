from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy (will be bound to app later)
db = SQLAlchemy()

# Constants
VALID_FIELD_TYPES = {"uint", "bool", "void", "enum", "object", "bitfield", "switch", "list"}
COMPLEX_TYPES = {'enum', 'object', 'bitfield'}
VALID_UINT_SIZES = [8, 16, 32, 64]
VALID_ENDIANNESS = ['big', 'little']
PARSNIP_VERSION = "1.0"

# Define models for different data structures
class Configuration(db.Model):
    __tablename__ = 'configurations'
    id = db.Column(db.Integer, primary_key=True)
    parser_name = db.Column(db.String, unique=True, nullable=False)
    entry_point = db.Column(db.String, nullable=False)
    uses_tcp_ip = db.Column(db.Boolean, nullable=False)
    uses_layer_2 = db.Column(db.Boolean, nullable=False)
    ethernet_protocol_number = db.Column(db.Integer, nullable=True)
    port_tuples = db.relationship('PortTuple', backref='configuration', cascade="all, delete-orphan", lazy=True)
    scope = db.Column(db.ARRAY(db.String), default=['general'])
    short_description = db.Column(db.String, nullable=True)
    long_description = db.Column(db.String, nullable=True)
    uses_udp = db.Column(db.Boolean, nullable=False)
    user_types = db.relationship('UserType', backref='configuration', cascade="all, delete-orphan", lazy=True)

    def as_dict(self):
        return {
            "id": self.id,
            "parser_name": self.parser_name,
            "entry_point": self.entry_point,
            "uses_tcp_ip": self.uses_tcp_ip,
            "uses_layer_2": self.uses_layer_2,
            "ethernet_protocol_number": self.ethernet_protocol_number,
            "port_tuples": [ut.as_dict(custom_keys=False) for ut in self.port_tuples],
            "scope": self.scope,
            "short_description": self.short_description,
            "long_description": self.long_description,
            "uses_udp": self.uses_udp,
            "user_types": [ut.as_dict(custom_keys=False) for ut in self.user_types]
        }

class UserType(db.Model):
    __tablename__ = 'usertypes'
    id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String, nullable=False)
    func_name = db.Column(db.String)
    return_type = db.Column(db.String)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id'), nullable=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "type_name": self.type_name,
                "func_name": self.func_name,
                "return_type": self.return_type
            }
        else:
            return {
                "id": self.id,
                "type_name": self.type_name,
                "return_type": self.return_type,
                "configuration_id": self.configuration_id
            }

class PortTuple(db.Model):
    __tablename__ = 'ports'
    id = db.Column(db.Integer, primary_key=True)
    protocol = db.Column(db.String, nullable=False)
    port = db.Column(db.Integer, nullable=False)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id'), nullable=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "protocol": self.protocol,
                "port": self.port
            }
        else:
            return {
                "id": self.id,
                "protocol": self.protocol,
                "port": self.port,
                "configuration_id": self.configuration_id
            }

class Bitfield(db.Model):
    __tablename__ = 'bitfields'
    id = db.Column(db.Integer, primary_key=True)
    bitfield_name = db.Column(db.String, nullable=False)
    bitfield_reference = db.Column(db.String, nullable=True)
    bitfield_note = db.Column(db.String, nullable=True)
    bitfield_size = db.Column(db.Integer, nullable=False)
    endianness = db.Column(db.String, nullable=True)
    fields = db.relationship("BitfieldField", backref="bitfield", cascade="all, delete-orphan")

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.bitfield_name,
                "reference": self.bitfield_reference,
                "notes": self.bitfield_note,
                "size": self.bitfield_size,
                "fields": [ut.as_dict(custom_keys=True) for ut in self.fields],
                "referenceCount": sum(1 for ut in self.fields if ut.reference_type is not None)
            }
        else:
            return {
                "id": self.id,
                "bitfield_name": self.bitfield_name,
                "bitfield_reference": self.bitfield_reference,
                "bitfield_note": self.bitfield_note,
                "bitfield_size": self.bitfield_size,
                "endianness": self.endianness,
                "fields": [ut.as_dict(custom_keys=False) for ut in self.fields]
            }

class BitfieldField(db.Model):
    __tablename__ = 'bitfield_fields'
    id = db.Column(db.Integer, primary_key=True)
    bitfield_id = db.Column(db.Integer, db.ForeignKey('bitfields.id'), nullable=False)
    field_name = db.Column(db.String, nullable=False)
    field_description = db.Column(db.String, nullable=True)
    field_note = db.Column(db.String, nullable=True)
    field_type = db.Column(db.String, nullable=False)
    reference_type = db.Column(db.String, nullable=True)
    field_scope = db.Column(db.String, nullable=True)
    bit_range = db.Column(db.String, nullable=False)
    starting_bit = db.Column(db.Integer, nullable=False)
    ending_bit = db.Column(db.Integer, nullable=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            data = {
                "name": self.field_name,
                "description": self.field_description,
                "notes": self.field_note,
                "type": self.field_type,
                "referenceType": self.reference_type,
                "bits": self.bit_range
            }
            if self.field_scope:
                data["scope"] = self.field_scope
            return data
        else:
            data = {
                "id": self.id,
                "bitfield_id": self.bitfield_id,
                "field_name": self.field_name,
                "field_description": self.field_description,
                "field_note": self.field_note,
                "field_type": self.field_type,
                "reference_type": self.reference_type,
                "bit_range": self.bit_range
            }
            if self.field_scope:
                data["field_scope"] = self.field_scope
            return data

class Enum(db.Model):
    __tablename__ = 'enums'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    size = db.Column(db.Integer, nullable=False)
    values = db.relationship('EnumValue', backref='enum', cascade="all, delete-orphan", lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.name,
                "reference": self.reference,
                "notes": self.note,
                "size": self.size,
                "values": [v.as_dict(custom_keys=True) for v in self.values]
            }
        else:
            return {
                "id": self.id,
                "name": self.name,
                "reference": self.reference,
                "note": self.note,
                "size": self.size,
                "values": [v.as_dict() for v in self.values]
            }

class EnumValue(db.Model):
    __tablename__ = 'enum_values'
    id = db.Column(db.Integer, primary_key=True)
    enum_id = db.Column(db.Integer, db.ForeignKey('enums.id'), nullable=False)
    field_name = db.Column(db.String, nullable=False)
    field_value = db.Column(db.String)
    log_value = db.Column(db.String)
    field_note = db.Column(db.String)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.field_name,
                "value": self.field_value,
                "log": self.log_value,
                "notes": self.field_note
            }
        else:
            return {
                "id": self.id,
                "enum_id": self.enum_id,
                "field_name": self.field_name,
                "field_value": self.field_value,
                "log_value": self.log_value,
                "field_note": self.field_note
            }

class Object(db.Model):
    __tablename__ = 'objects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    log_independently = db.Column(db.Boolean, default=False, nullable=False)
    log_with_parent = db.Column(db.Boolean, default=True, nullable=False)
    endianness = db.Column(db.String)
    scope = db.Column(db.String, default='general', nullable=False)
    depends_on = db.relationship('ObjectDependency', backref='object', cascade="all, delete-orphan", lazy=True)
    fields = db.relationship('ObjectField', backref='object', cascade="all, delete-orphan", lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "Reference": self.reference,
                "Notes": self.note,
                "LogIndependently": self.log_independently,
                "LogWithParent": self.log_with_parent,
                "Endianness": self.endianness,
                "Scope": self.scope,
                "DependsOn": [dep.as_dict(custom_keys=True) for dep in self.depends_on],
                "Fields": [field.as_dict(custom_keys=True) for field in self.fields]
            }
        else:
            return {
                "id": self.id,
                "name": self.name,
                "reference": self.reference,
                "note": self.note,
                "log_independently": self.log_independently,
                "log_with_parent": self.log_with_parent,
                "endianness": self.endianness,
                "scope": self.scope,
                "depends_on": [dep.as_dict() for dep in self.depends_on],
                "fields": [field.as_dict() for field in self.fields]
            }

class ObjectDependency(db.Model):
    __tablename__ = 'object_dependencies'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)
    name = db.Column(db.String, nullable=False)
    type = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    notes = db.Column(db.String)
    endianness = db.Column(db.String)
    size = db.Column(db.Integer)
    reference_type = db.Column(db.String)
    reference_scope = db.Column(db.String)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "Type": self.type,
                "Description": self.description,
                "Notes": self.notes,
                "Endianness": self.endianness,
                "Size": self.size,
                "ReferenceType": self.reference_type,
                "ReferenceScope": self.reference_scope
            }
        else:
            return {
                "id": self.id,
                "object_id": self.object_id,
                "name": self.name,
                "type": self.type,
                "description": self.description,
                "notes": self.notes,
                "endianness": self.endianness,
                "size": self.size,
                "reference_type": self.reference_type,
                "reference_scope": self.reference_scope
            }

class ObjectField(db.Model):
    __tablename__ = 'object_fields'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)
    offset = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    type = db.Column(db.String, nullable=False)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    inputs = db.Column(db.JSON)
    additional_inputs = db.Column(db.JSON)
    conditional_fields = db.Column(db.JSON)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Offset": self.offset,
                "Name": self.name,
                "Description": self.description,
                "Type": self.type,
                "Size": self.size,
                "Notes": self.notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "Inputs": self.inputs,
                "AdditionalInputs": self.additional_inputs,
                "ConditionalFields": self.conditional_fields,
                "UntilCondition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "object_id": self.object_id,
                "offset": self.offset,
                "name": self.name,
                "description": self.description,
                "type": self.type,
                "size": self.size,
                "notes": self.notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "inputs": self.inputs,
                "additional_inputs": self.additional_inputs,
                "conditional_fields": self.conditional_fields,
                "until_condition": self.until_condition
            }

class Switch(db.Model):
    __tablename__ = 'switches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)
    default_action = db.relationship('SwitchDefaultAction', backref='switch', uselist=False, cascade="all, delete-orphan", lazy=True)
    until_condition = db.Column(db.JSON)
    dependencies = db.relationship('SwitchDependency', backref='switch', cascade="all, delete-orphan", lazy=True)
    options = db.relationship('SwitchOption', backref='switch', cascade="all, delete-orphan", lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "DefaultAction": self.default_action.as_dict(custom_keys=True) if self.default_action else None,
                "UntilCondition": self.until_condition,
                "Dependencies": [dep.as_dict(custom_keys=True) for dep in self.dependencies],
                "Options": [opt.as_dict(custom_keys=True) for opt in self.options]
            }
        else:
            return {
                "id": self.id,
                "name": self.name,
                "object_id": self.object_id,
                "default_action": self.default_action.as_dict() if self.default_action else None,
                "until_condition": self.until_condition,
                "dependencies": [dep.as_dict() for dep in self.dependencies],
                "options": [opt.as_dict() for opt in self.options]
            }

class SwitchDependency(db.Model):
    __tablename__ = 'switch_dependencies'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False)
    name = db.Column(db.String, nullable=False)
    type = db.Column(db.String, nullable=False)
    size = db.Column(db.Integer)
    reference_type = db.Column(db.String)
    reference_scope = db.Column(db.String)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "Type": self.type,
                "Size": self.size,
                "ReferenceType": self.reference_type,
                "ReferenceScope": self.reference_scope
            }
        else:
            return {
                "id": self.id,
                "switch_id": self.switch_id,
                "name": self.name,
                "type": self.type,
                "size": self.size,
                "reference_type": self.reference_type,
                "reference_scope": self.reference_scope
            }

class SwitchOption(db.Model):
    __tablename__ = 'switch_options'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False)
    value = db.Column(db.String, nullable=False)
    action_name = db.Column(db.String, nullable=False)
    action_description = db.Column(db.String)
    action_type = db.Column(db.String, nullable=False)
    action_size = db.Column(db.Integer)
    action_notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Value": self.value,
                "ActionName": self.action_name,
                "ActionDescription": self.action_description,
                "ActionType": self.action_type,
                "ActionSize": self.action_size,
                "ActionNotes": self.action_notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "UntilCondition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "switch_id": self.switch_id,
                "value": self.value,
                "action_name": self.action_name,
                "action_description": self.action_description,
                "action_type": self.action_type,
                "action_size": self.action_size,
                "action_notes": self.action_notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "until_condition": self.until_condition
            }

class SwitchDefaultAction(db.Model):
    __tablename__ = 'switch_default_actions'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False, unique=True)
    type = db.Column(db.String)
    name = db.Column(db.String)
    description = db.Column(db.String)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Type": self.type,
                "Name": self.name,
                "Description": self.description,
                "Size": self.size,
                "Notes": self.notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "UntilCondition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "switch_id": self.switch_id,
                "type": self.type,
                "name": self.name,
                "description": self.description,
                "size": self.size,
                "notes": self.notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "until_condition": self.until_condition
            }