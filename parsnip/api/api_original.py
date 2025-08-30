#import packages, Flask for the routes SQL alchemy for SQL help
from flask import Flask, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
import json
import io
import zipfile

# Constants
VALID_FIELD_TYPES = {"uint", "bool", "void", "enum", "object", "bitfield", "switch", "list"} # add time as a valid type

# Initialize Flask app
app = Flask(__name__)

# Set up PostgreSQL database URI (replace with your actual database URI)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@db/mydb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Define models for different data structures
#Configuration Model. includes Parser_name, entry_point, uses_tcp_ip, uses_layer_2, ethernet_protocol_number, port_tuples, scope, description, user_types
class Configuration(db.Model):
    __tablename__ = 'configurations'
    id = db.Column(db.Integer, primary_key=True)
    parser_name = db.Column(db.String, unique=True, nullable=False)
    entry_point = db.Column(db.String, nullable=False)
    uses_tcp_ip = db.Column(db.Boolean, nullable=False)
    uses_layer_2 = db.Column(db.Boolean, nullable=False)
    ethernet_protocol_number = db.Column(db.Integer, nullable=True)
    #port_tuples = db.Column(db.ARRAY(db.String), nullable=True)
    #create new class for ports and include the relationship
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
            #"port_tuples": self.port_tuples,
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

    # Make sure to add the configuration_id column here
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

#Bitfield. includes bitfield_name, bitfield_reference, bitfield_note, bitfield_size, and fields which contains more info for bitfield fields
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

#linked to bitfields by ID, contains field_name, field_description, field_note, field_type, and reference type as well as starting bit and ending bit
class BitfieldField(db.Model):
    __tablename__ = 'bitfield_fields'

    id = db.Column(db.Integer, primary_key=True)
    bitfield_id = db.Column(db.Integer, db.ForeignKey('bitfields.id'), nullable=False)

    field_name = db.Column(db.String, nullable=False)
    field_description = db.Column(db.String, nullable=True)
    field_note = db.Column(db.String, nullable=True)
    field_type = db.Column(db.String, nullable=False)
    reference_type = db.Column(db.String, nullable=True)
    #add scope field
    field_scope = db.Column(db.String, nullable=True)

    #add bit range
    bit_range = db.Column(db.String, nullable=False)
    #should i keep these fields & just concatenate for download??
    starting_bit = db.Column(db.Integer, nullable=False)
    ending_bit = db.Column(db.Integer, nullable=True)  # Optional for single-bit fields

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

#Enums. includes, name, reference, note, size, values which contains Enum fields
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

#objects, includes, name, reference, note, log_independently, log_with_parent, endianess, scope, depends_on, and fields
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

#used by the depends_on field, linked by object id, includes name, type, description, notes, endianess, size, reference type, reference structure
class ObjectDependency(db.Model):
    __tablename__ = 'object_dependencies'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)

    name = db.Column(db.String, nullable=False)
    type = db.Column(db.String, nullable=False)  # Valid data type or enum
    description = db.Column(db.String)
    notes = db.Column(db.String)
    endianness = db.Column(db.String)

    # Size-based
    size = db.Column(db.Integer)

    # Reference type structure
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

#object fields list, linked on object_id, inclues offset, name, description, type, size, notes, reference_type, element_type, inputs, additional inputs, conditional fields
class ObjectField(db.Model):
    __tablename__ = 'object_fields'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)

    offset = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    type = db.Column(db.String, nullable=False)  # enum, object, bitfield, switch, list, or valid type
    size = db.Column(db.Integer)
    notes = db.Column(db.String)

    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)

    # Inputs
    inputs = db.Column(db.JSON)
    additional_inputs = db.Column(db.JSON)

    # Conditional Fields
    conditional_fields = db.Column(db.JSON)

    # Until Field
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

#switches, linked by object ID, contains name, default action, until_condition, dependencies, options
class Switch(db.Model):
    __tablename__ = 'switches'
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String, nullable=False)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)

    default_action = db.relationship(
        'SwitchDefaultAction',
        backref='switch',
        uselist=False,
        cascade="all, delete-orphan",
        lazy=True
    )
    until_condition = db.Column(db.JSON)  # same structure as object’s until (ENDOFDATA or COUNT)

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

#switch dependency, linked on switch id. includes, name, type, size, reference_type, reference_scope
class SwitchDependency(db.Model):
    __tablename__ = 'switch_dependencies'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False)

    name = db.Column(db.String, nullable=False)
    type = db.Column(db.String, nullable=False)  # valid type or enum

    # Size-based
    size = db.Column(db.Integer)

    # Reference-based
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

#switch options linked on switch ID, includes value, and all actions as well as until conditions
class SwitchOption(db.Model):
    __tablename__ = 'switch_options'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False)

    value = db.Column(db.String, nullable=False)  # must match type of dependency

    # Action structure
    action_name = db.Column(db.String, nullable=False)
    action_description = db.Column(db.String)
    action_type = db.Column(db.String, nullable=False)  # valid type OR enum/bitfield/object
    action_size = db.Column(db.Integer)
    action_notes = db.Column(db.String)

    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)

    until_condition = db.Column(db.JSON)  # same format as in ObjectField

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

    # If the default is "void", all other fields can be null
    type = db.Column(db.String)  # valid type or enum/bitfield/object
    name = db.Column(db.String)
    description = db.Column(db.String)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    until_condition = db.Column(db.JSON)  # ENDOFDATA or COUNT-based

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

#initialize database
with app.app_context():
    db.create_all()


COMPLEX_TYPES = {'enum', 'object', 'bitfield'}
VALID_UINT_SIZES = [8, 16, 32, 64]
VALID_ENDIANNESS = ['big', 'little']

def validate_configuration_data(data):
    required_fields = ['parser_name', 'entry_point', 'uses_tcp_ip', 'uses_layer_2']
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('parser_name'), str):
        return {"error": "'parser_name' must be a string"}, 400
    if not isinstance(data.get('entry_point'), str):
        return {"error": "'entry_point' must be a string"}, 400
    if not isinstance(data.get('uses_tcp_ip'), bool):
        return {"error": "'uses_tcp_ip' must be a boolean"}, 400
    if not isinstance(data.get('uses_layer_2'), bool):
        return {"error": "'uses_layer_2' must be a boolean"}, 400
    if data['uses_tcp_ip'] and data['uses_layer_2']:
        return {"error": "'uses_layer_2' must be False if 'uses_tcp_ip' is True"}, 400
    if data['uses_layer_2'] and 'ethernet_protocol_number' not in data:
        return {"error": "'ethernet_protocol_number' is required if 'uses_layer_2' is True"}, 400
    if data['uses_tcp_ip'] and data.get('port_tuples'):
        if len(set(data['port_tuples'])) != len(data['port_tuples']):
            return {"error": "'port_tuples' must contain unique entries"}, 400
    if data.get('ethernet_protocol_number') and not isinstance(data.get('ethernet_protocol_number'), int):
        return {"error": "'ethernet_protocol_number' must be an integer"}, 400
    if data.get('port_tuples') and not isinstance(data.get('port_tuples'), list):
        return {"error": "'port_tuples' must be a list of strings"}, 400
    if data.get('scope') and not isinstance(data.get('scope'), list):
        return {"error": "'scope' must be a list of strings"}, 400
    # added check for short & long description field
    if data.get('short_description') and not isinstance(data.get('short_description'), str):
        return {"error": "'short description must be a string"}, 400
    if data.get('long_description') and not isinstance(data.get('long_description'), str):
        return {"error": "'long description must be a string"}, 400
    if not isinstance(data.get('uses_udp'), bool):
        return {"error": "'uses_udp must be a boolean"}, 400

    # Default scope if not provided
    if 'scope' not in data:
        data['scope'] = ["general"]

    # Validate user_types structure
    user_types = data.get('user_types', [])
    if not isinstance(user_types, list):
        return {"error": "'user_types' must be a list"}, 400

    valid_types = {"uint", "int", "float", "bytes", "void", "bool"}
    for ut in user_types:
        if not all(k in ut for k in ("type_name", "interpretation_function_name", "function_return_type")):
            return {"error": "Each user_type must include 'type_name', 'interpretation_function_name', and 'function_return_type'"}, 400
        if ut["function_return_type"] not in valid_types:
            return {"error": f"Invalid function return type: {ut['function_return_type']}"}, 400

    #should i include valid ports & protocols for port_tuples??
    port_tuples = data.get('port_tuples', [])
    if not isinstance(port_tuples, list):
        return {"error": "'port_tuples' must be a list"}, 400

    for ut in port_tuples:
        if not all(k in ut for k in ("protocol", "port")):
            return {"error": "Each port_tuple must include 'protocol' and 'port'"}, 400

    return None, None

# validation functions
def validate_bitfield_data(data):
    required_fields = ['bitfield_name', 'bitfield_size']
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data['bitfield_name'], str):
        return {"error": "'bitfield_name' must be a string"}, 400

    if not isinstance(data['bitfield_size'], int) or data['bitfield_size'] not in VALID_UINT_SIZES:
        return {"error": f"'bitfield_size' must be one of: {VALID_UINT_SIZES}"}, 400

    if 'endianness' in data and data['endianness'] not in VALID_ENDIANNESS:
        return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    # Optional fields
    if 'bitfield_reference' in data and not isinstance(data['bitfield_reference'], str):
        return {"error": "'bitfield_reference' must be a string"}, 400

    if 'bitfield_note' in data and not isinstance(data['bitfield_note'], str):
        return {"error": "'bitfield_note' must be a string"}, 400

    return None, None

def validate_bitfield_field_data(data):
    required_fields = ['field_name', 'field_type']
    if 'bit_range' not in data and 'starting_bit' not in data:
        return {"error": "Either 'bit_range' or 'starting_bit' is required"}, 400

    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data['field_name'], str):
        return {"error": "'field_name' must be a string"}, 400
    if not isinstance(data['field_type'], str):
        return {"error": "'field_type' must be a string"}, 400

    if data['field_type'] not in VALID_FIELD_TYPES:
        return {"error": f"'field_type' must be one of: {', '.join(VALID_FIELD_TYPES)}"}, 400

    if data['field_type'] == 'enum':
        ref_type = data.get('reference_type')
        if ref_type is None or (isinstance(ref_type, str) and not ref_type.strip()):
            return {"error": "'reference_type' is required when 'field_type' is 'enum'"}, 400

    # Optional strings
    for optional in ['field_description', 'field_note', 'field_scope', 'reference_type']:
        if optional in data and data[optional] is not None and not isinstance(data[optional], str):
            return {"error": f"'{optional}' must be a string"}, 400

    # Bit range
    if 'bit_range' in data:
        if not isinstance(data['bit_range'], str):
            return {"error": "'bit_range' must be a string in the format 'x' or 'x..y'"}, 400
        try:
            if '..' in data['bit_range']:
                start, end = map(int, data['bit_range'].split('..'))
                if start > end:
                    return {"error": "'bit_range' start cannot be greater than end"}, 400
            else:
                int(data['bit_range'])  # Validate single-bit
        except ValueError:
            return {"error": "'bit_range' must contain valid integers"}, 400
    else:
        # Use starting_bit / ending_bit
        if not isinstance(data['starting_bit'], int):
            return {"error": "'starting_bit' must be an integer"}, 400
        if 'ending_bit' in data:
            if data['ending_bit'] is not None and not isinstance(data['ending_bit'], int):
                return {"error": "'ending_bit' must be an integer"}, 400
            if data.get('ending_bit') is not None and data['starting_bit'] > data['ending_bit']:
                return {"error": "'starting_bit' cannot be greater than 'ending_bit'"}, 400

    # Optional endianness
    if 'endianness' in data and data['endianness'] not in ['big', 'little', None]:
        return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None

def validate_enum_data(data):
    # Check if 'name' is a string
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400

    # Check if 'reference' is a string if provided
    if not isinstance(data.get('reference', ''), str):
        return {"error": "'reference' must be a string if provided"}, 400

    # Check if 'note' is a string if provided
    if not isinstance(data.get('note', ''), str):
        return {"error": "'note' must be a string if provided"}, 400

    # Check if 'size' is a non-negative integer and part of valid values
    if data.get('size') is None or not isinstance(data.get('size'), int) or data.get('size') < 0:
        return {"error": "'size' must be a non-negative integer"}, 400

    if data.get('size') not in [8, 16, 32, 64]:
        return {"error": "'size' must be one of the following values: 8, 16, 32, 64"}, 400

    return None, None

def validate_enum_value_data(data):
    # Check for missing required fields
    required_fields = ["field_value", "field_name", "log_value"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    # Check if 'field_value' is a string
    if not isinstance(data.get('field_value'), str):
        return {"error": "'field_value' must be a string"}, 400

    # Check if 'log_value' is a string
    if not isinstance(data.get('log_value'), str):
        return {"error": "'log_value' must be a string"}, 400

    # Optionally, check if 'field_note' is a string (optional field)
    if 'field_note' in data and not isinstance(data.get('field_note'), str):
        return {"error": "'field_note' must be a string if provided"}, 400

    return None, None

def validate_object_field_data(data):
    required_fields = ["offset", "name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('offset'), int):
        return {"error": "'offset' must be an integer"}, 400
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if data['type'] not in VALID_FIELD_TYPES:
        return {"error": f"'type' must be one of {', '.join(VALID_FIELD_TYPES)}"}, 400

    # If the type requires a reference_type, validate it
    if data['type'] in ['enum', 'object', 'bitfield', 'switch']:
        if not data.get('reference_type'):
            return {"error": "'reference_type' is required when 'type' is one of ['enum', 'object', 'bitfield', 'switch']"}, 400

    return None, None

def validate_switch_field_data(data):
    required_fields = ["name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if data['type'] not in VALID_FIELD_TYPES:
        return {"error": f"'type' must be one of {', '.join(VALID_FIELD_TYPES)}"}, 400

    # If the type requires a reference_type, validate it
    if data['type'] in ['enum', 'object', 'bitfield', 'switch']:
        if not data.get('reference_type'):
            return {"error": "'reference_type' is required when 'type' is one of ['enum', 'object', 'bitfield', 'switch']"}, 400

    return None, None

def validate_object_dependency_data(data):
    required_fields = ["name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data["name"], str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data["type"], str):
        return {"error": "'type' must be a string"}, 400

    if "size" in data and not isinstance(data["size"], int):
        return {"error": "'size' must be an integer if provided"}, 400
    if "reference_type" in data and not isinstance(data["reference_type"], str):
        return {"error": "'reference_type' must be a string if provided"}, 400
    if "reference_scope" in data and not isinstance(data["reference_scope"], str):
        return {"error": "'reference_scope' must be a string if provided"}, 400

    if data['type'] in COMPLEX_TYPES:
        if 'reference_type' not in data or not isinstance(data['reference_type'], str):
            return {"error": "'reference_type' is required when 'type' is enum/object/bitfield"}, 400
        if 'reference_scope' not in data or not isinstance(data['reference_scope'], str):
            return {"error": "'reference_scope' is required when 'reference_type' is provided"}, 400

    return None, None

def validate_switch_dependency_data(data):
    required_fields = ["name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data["name"], str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data["type"], str):
        return {"error": "'type' must be a string"}, 400

    if "size" in data and not isinstance(data["size"], int):
        return {"error": "'size' must be an integer if provided"}, 400
    if "reference_type" in data and not isinstance(data["reference_type"], str):
        return {"error": "'reference_type' must be a string if provided"}, 400
    if "reference_scope" in data and not isinstance(data["reference_scope"], str):
        return {"error": "'reference_scope' must be a string if provided"}, 400

    if data['type'] in COMPLEX_TYPES:
        if 'reference_type' not in data or not isinstance(data['reference_type'], str):
            return {"error": "'reference_type' is required when 'type' is enum/object/bitfield"}, 400
        if 'reference_scope' not in data or not isinstance(data['reference_scope'], str):
            return {"error": "'reference_scope' is required when 'reference_type' is provided"}, 400

    return None, None

def validate_switch_option_data(data):
    required_fields = ["value", "action_name", "action_type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data["value"], str):
        return {"error": "'value' must be a string"}, 400
    if not isinstance(data["action_name"], str):
        return {"error": "'action_name' must be a string"}, 400
    if not isinstance(data["action_type"], str):
        return {"error": "'action_type' must be a string"}, 400

    if "action_description" in data and not isinstance(data["action_description"], str):
        return {"error": "'action_description' must be a string if provided"}, 400
    if "action_size" in data and not isinstance(data["action_size"], int):
        return {"error": "'action_size' must be an integer if provided"}, 400
    if "action_notes" in data and not isinstance(data["action_notes"], str):
        return {"error": "'action_notes' must be a string if provided"}, 400
    if "reference_type" in data and not isinstance(data["reference_type"], str):
        return {"error": "'reference_type' must be a string if provided"}, 400
    if "element_type" in data and not isinstance(data["element_type"], str):
        return {"error": "'element_type' must be a string if provided"}, 400
    if "reference_scope" in data and not isinstance(data["reference_scope"], str):
        return {"error": "'reference_scope' must be a string if provided"}, 400
    if "until_condition" in data and not isinstance(data["until_condition"], dict):
        return {"error": "'until_condition' must be a JSON object (dict) if provided"}, 400

    return None, None

def validate_usertype_data(data):
    required_fields = ["type_name"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('type_name'), str):
        return {"error": "'type_name' must be a string"}, 400

    # If func_name is provided, validate it as a string
    if data.get('func_name') and not isinstance(data.get('func_name'), str):
        return {"error": "'func_name' must be a string if provided"}, 400

    # If return_type is provided, validate it as a string
    if data.get('return_type') and not isinstance(data.get('return_type'), str):
        return {"error": "'return_type' must be a string if provided"}, 400

    return None, None

def validate_porttuple_data(data):
    required_fields = ["protocol", "port"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('protocol'), str):
        return {"error": "'type_name' must be a string"}, 400

    # If func_name is provided, validate it as a string
    if data.get('port') and not isinstance(data.get('port'), int):
        return {"error": "'func_name' must be a string if provided"}, 400

    return None, None

PARSNIP_VERSION = "1.0"
#configuration routes
@app.route('/configurations/<string:parser_name>', methods=['GET'])
def get_configuration(parser_name):
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        # Auto-create with default values
        config = Configuration(
            parser_name=parser_name,
            entry_point="",
            uses_tcp_ip=True,
            uses_layer_2=False,
            uses_udp=False,
            port_tuples=[],
            scope=["general"],
            short_description="",
            long_description=""
        )
        db.session.add(config)
        db.session.commit()
    return jsonify(config.as_dict()), 200

@app.route('/configurations/<string:parser_name>/download', methods=['GET'])
def download_configuration_il(parser_name):
    config = Configuration.query.filter_by(parser_name=parser_name).first()

    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    # Get dictionary from model
    #il_content = json.dumps(config.as_dict(), indent=2)

    raw_dict = config.as_dict()

     # Map to custom field names for download
    custom_dict = {
        "ParsnipVersion": PARSNIP_VERSION,
        "Protocol": raw_dict["parser_name"],
        "protocolShortDescription": raw_dict["short_description"],
        "protocolLongDescription": raw_dict["long_description"],
        "Ports": [ut.as_dict(custom_keys=True) for ut in config.port_tuples],
        #"Ports": raw_dict["port_tuples"],
        "usesTCP": raw_dict["uses_tcp_ip"],
        "usesUDP": raw_dict["uses_udp"],
        "usesLayer2": raw_dict["uses_layer_2"],
        #"CustomFieldTypes": raw_dict["user_types"],
        "CustomFieldTypes": [ut.as_dict(custom_keys=True) for ut in config.user_types],
        "EntryPoint": raw_dict["entry_point"],
        "Scopes": raw_dict["scope"]
    }

    # Convert to formatted JSON
    il_content = json.dumps(custom_dict, indent=2)

    # Create zip in memory
    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.writestr(f"config.json", il_content)

    memory_file.seek(0)

    # Return the zip file
    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f"{parser_name}.zip"
    )

#edit config route
@app.route('/configurations/<string:parser_name>', methods=['PUT'])
def update_configuration(parser_name):
    data = request.get_json()
    data['parser_name'] = parser_name

    config = Configuration.query.filter_by(parser_name=parser_name).first()
    #if not config:
        # return jsonify({"error": "Configuration not found"}), 404

    # Inject parser_name into the data so validation works
    #data['parser_name'] = parser_name

    # Validate both logic and structure
    #error_response, error_code = validate_configuration_data(data)
    #if error_response:
        #return jsonify(error_response), error_code

    if not config:
        config = Configuration(
            parser_name=parser_name,
            entry_point="",
            uses_tcp_ip=True,
            uses_layer_2=False,
            uses_udp=False,
            port_tuples=[],
            scope=["general"],
            short_description="",
            long_description=""
        )
        db.session.add(config)

    error_response, error_code = validate_configuration_data(data)
    if error_response:
        return jsonify(error_response), error_code

    # Apply updates
    config.entry_point = data.get('entry_point', config.entry_point)
    config.uses_tcp_ip = data.get('uses_tcp_ip', config.uses_tcp_ip)
    config.uses_layer_2 = data.get('uses_layer_2', config.uses_layer_2)
    config.ethernet_protocol_number = data.get('ethernet_protocol_number', config.ethernet_protocol_number)
    config.port_tuples = data.get('port_tuples', config.port_tuples)
    config.scope = data.get('scope', config.scope)
    config.short_description = data.get('short_description', config.short_description)
    config.long_description = data.get('long_description', config.long_description)

    db.session.commit()
    return jsonify({"message": "Configuration updated."}), 200

# PortTuple Routes
# GET all port tuples
@app.route('/porttuples', methods=['GET'])
def get_porttuples():
    porttuples = PortTuple.query.all()
    return jsonify([
        {
            "id": ut.id,
            "protocol": ut.protocol,
            "port": ut.port,
            "configuration_id": ut.configuration_id
        }
        for ut in porttuples
    ]), 200

# GET a single port tuple by ID
@app.route('/porttuples/<int:id>', methods=['GET'])
def get_porttuple(id):
    porttuple = PortTuple.query.get_or_404(id)
    return jsonify({
        "id": porttuple.id,
        "protocol": porttuple.protocol,
        "port": porttuple.port,
        "configuration_id": porttuple.configuration_id
    }), 200

# POST: Create a new port tuple
@app.route('/porttuples', methods=['POST'])
def add_porttuple():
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

# PUT: Update an existing port tuple by ID
@app.route('/porttuples/<int:id>', methods=['PUT'])
def update_porttuple(id):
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

# DELETE a port tuple  by ID
@app.route('/porttuples/<int:id>', methods=['DELETE'])
def delete_porttuple(id):
    porttuple = PortTuple.query.get_or_404(id)
    db.session.delete(porttuple)
    db.session.commit()
    return '', 204

# UserType Routes
# GET all usertypes
@app.route('/usertypes', methods=['GET'])
def get_usertypes():
    usertypes = UserType.query.all()
    return jsonify([
        {
            "id": ut.id,
            "type_name": ut.type_name,
            "func_name": ut.func_name,
            "return_type": ut.return_type,
            "configuration_id": ut.configuration_id
        }
        for ut in usertypes
    ]), 200

# GET a single usertype by ID
@app.route('/usertypes/<int:id>', methods=['GET'])
def get_usertype(id):
    usertype = UserType.query.get_or_404(id)
    return jsonify({
        "id": usertype.id,
        "type_name": usertype.type_name,
        "func_name": usertype.func_name,
        "return_type": usertype.return_type,
        "configuration_id": usertype.configuration_id
    }), 200

# POST: Create a new usertype
@app.route('/usertypes', methods=['POST'])
def add_usertype():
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

# PUT: Update an existing usertype by ID
@app.route('/usertypes/<int:id>', methods=['PUT'])
def update_usertype(id):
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

# DELETE a usertype by ID
@app.route('/usertypes/<int:id>', methods=['DELETE'])
def delete_usertype(id):
    usertype = UserType.query.get_or_404(id)
    db.session.delete(usertype)
    db.session.commit()
    return '', 204

# Enum Routes
@app.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify([{
        "id": enum.id,
        "name": enum.name,
        "reference": enum.reference,
        "note": enum.note,
        "size": enum.size,
    } for enum in enums]), 200

@app.route('/enums/<int:id>', methods=['GET'])
def get_enum(id):
    enum = Enum.query.get(id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404

    return jsonify({
        "id": enum.id,
        "name": enum.name,
        "reference": enum.reference,
        "note": enum.note,
        "size": enum.size,
        "values": [{
            "id": val.id,
            "field_name": val.field_name,
            "field_value": val.field_value,

            "log_value": val.log_value,
            "field_note": val.field_note,
        } for val in enum.values]
    }), 200

@app.route('/enums', methods=['POST'])
def add_enum():
    data = request.get_json()

    error_response, error_code = validate_enum_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_enum = Enum(
        name=data["name"],
        reference=data.get("reference"),
        note=data.get("note"),
        size=data.get("size", 0),
    )
    db.session.add(new_enum)
    db.session.commit()
    return jsonify({"message": f"Enum '{data['name']}' added successfully."}), 201

@app.route('/enums/<int:id>', methods=['DELETE'])
def delete_enum(id):
    enum = Enum.query.filter_by(id=id).first()
    if enum:
        db.session.delete(enum)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Enum not found"}), 404

@app.route('/enums/<int:id>', methods=['PUT'])
def update_enum(id):
    data = request.get_json()
    enum = Enum.query.filter_by(id=id).first()

    error_response, error_code = validate_enum_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if enum:
        enum.name = data.get("name", enum.name)
        enum.reference = data.get("reference", enum.reference)
        enum.note = data.get("note", enum.note)
        enum.size = data.get("size", enum.size)
        db.session.commit()
        return jsonify({"message": "Enum updated successfully."}), 200
    return jsonify({"error": "Enum not found"}), 404

# Get all values for a given enum
@app.route('/enums/<int:enum_id>/values', methods=['GET'])
def get_enum_values(enum_id):
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404

    return jsonify([{
        "id": val.id,
        "field_name": val.field_name,
        "field_value": val.field_value,
        "log_value": val.log_value,
        "field_note": val.field_note,
    } for val in enum.values]), 200

# Add a value to a given enum
@app.route('/enums/<int:enum_id>/values', methods=['POST'])
def add_enum_value(enum_id):
    enum = Enum.query.get(enum_id)
    if not enum:
        return jsonify({"error": "Enum not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_value = EnumValue(
        enum_id=enum_id,
        field_name=data["field_name"],
        field_value=data.get("field_value"),
        log_value=data.get("log_value"),
        field_note=data.get("field_note"),
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"message": "Enum value added successfully.", "id": new_value.id}), 201

@app.route('/enums/download', methods=['GET'])
def download_enums_il():
    try:
        enums = Enum.query.all()
        enums_dict = [e.as_dict(custom_keys=True) for e in enums]
        il_content = json.dumps(enums_dict,indent=2)

        # Create zip in memory
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"enums.json", il_content)

        memory_file.seek(0)

        # Return the zip file
        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"enums.zip"
        )
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}, 500

# Get a specific enum value
@app.route('/enumvalues/<int:id>', methods=['GET'])
def get_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404

    return jsonify({
        "id": val.id,
        "field_name": val.field_name,
        "field_value": val.field_value,
        "log_value": val.log_value,
        "field_note": val.field_note,
        "enum_id": val.enum_id
    }), 200

# Update a specific enum value
@app.route('/enumvalues/<int:id>', methods=['PUT'])
def update_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_enum_value_data(data)
    if error_response:
        return jsonify(error_response), error_code

    val.field_name = data.get("field_name", val.field_name)
    val.field_value = data.get("field_value", val.field_value)
    val.log_value = data.get("log_value", val.log_value)
    val.field_note = data.get("field_note", val.field_note)

    db.session.commit()
    return jsonify({"message": "Enum value updated successfully."}), 200

# Delete a specific enum value
@app.route('/enumvalues/<int:id>', methods=['DELETE'])
def delete_enum_value(id):
    val = EnumValue.query.get(id)
    if not val:
        return jsonify({"error": "Enum value not found"}), 404

    db.session.delete(val)
    db.session.commit()
    return '', 204

# Bitfield Routes
# GET all bitfields
@app.route('/bitfields', methods=['GET'])
def get_bitfields():
    bitfields = Bitfield.query.all()
    return jsonify([{
        "id": b.id,
        "bitfield_name": b.bitfield_name,
        "bitfield_reference": b.bitfield_reference,
        "bitfield_note": b.bitfield_note,
        "bitfield_size": b.bitfield_size,
        "endianness": b.endianness
    } for b in bitfields]), 200

# GET a specific bitfield
@app.route('/bitfields/<int:id>', methods=['GET'])
def get_bitfield(id):
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify({
        "id": bitfield.id,
        "bitfield_name": bitfield.bitfield_name,
        "bitfield_reference": bitfield.bitfield_reference,
        "bitfield_note": bitfield.bitfield_note,
        "bitfield_size": bitfield.bitfield_size,
        "endianness": bitfield.endianness
    }), 200

# CREATE a bitfield
@app.route('/bitfields', methods=['POST'])
def add_bitfield():
    data = request.get_json()
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield = Bitfield(
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('endianness')
    )
    db.session.add(bitfield)
    db.session.commit()
    return jsonify({"message": f"Bitfield '{bitfield.bitfield_name}' created successfully", "id": bitfield.id}), 201

# DELETE a bitfield
@app.route('/bitfields/<int:id>', methods=['DELETE'])
def delete_bitfield(id):
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    db.session.delete(bitfield)
    db.session.commit()
    return '', 204

# UPDATE a bitfield
@app.route('/bitfields/<int:id>', methods=['PUT'])
def update_bitfield(id):
    bitfield = Bitfield.query.get(id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json()
    error_response, status = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), status

    bitfield.bitfield_name = data['bitfield_name']
    bitfield.bitfield_reference = data.get('bitfield_reference')
    bitfield.bitfield_note = data.get('bitfield_note')
    bitfield.bitfield_size = data['bitfield_size']
    bitfield.endianness = data.get('endianness')

    db.session.commit()
    return jsonify({"message": "Bitfield updated successfully"}), 200

# GET fields of a specific bitfield
@app.route('/bitfields/<int:bitfield_id>/fields', methods=['GET'])
def get_bitfield_fields(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    return jsonify([{
        "id": f.id,
        "field_name": f.field_name,
        "field_description": f.field_description,
        "field_note": f.field_note,
        "field_type": f.field_type,
        "reference_type": f.reference_type,
        "bit_range": f.bit_range,
        "starting_bit": f.starting_bit,
        "ending_bit": f.ending_bit,
        "field_scope": f.field_scope
    } for f in bitfield.fields]), 200

# GET bitfields in json format to download
@app.route('/bitfields/download', methods=['GET'])
def download_bitfields_il():
    try:
        #use as example to extract all the bitfields
        bitfields = Bitfield.query.all()

        bitfields_dict = [b.as_dict(custom_keys=True) for b in bitfields]
        # Get dictionary from model
        il_content = json.dumps(bitfields_dict, indent=2)

        #raw_dict = bitfields.as_dict()

        # Create zip in memory
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"bitfields.json", il_content)

        memory_file.seek(0)

        # Return the zip file
        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"bitfields.zip"
        )

    except Exception as e:
        print(f"ERROR: {e}")
        return {"error": str(e)}, 500

# UPDATE a bitfield field
@app.route('/bitfield-fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    data = request.get_json()
    error_response, status = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), status

    field.field_name = data['field_name']
    field.field_description = data.get('field_description')
    field.field_note = data.get('field_note')
    field.field_type = data['field_type']
    field.reference_type = data.get('reference_type')
    field.starting_bit = data.get('starting_bit')
    field.ending_bit = data.get('ending_bit')
    field.bit_range = data.get('bit_range')
    field.field_scope = data.get('field_scope')

    db.session.commit()
    return jsonify({"message": "Bitfield field updated"}), 200

# DELETE a bitfield field
@app.route('/bitfield-fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    db.session.delete(field)
    db.session.commit()
    return '', 204

@app.route('/objects/download', methods=['GET'])
def download_objects_il():
    try:
        objects = Object.query.all()
        objects_dict = [obj.as_dict(custom_keys=True) for obj in objects]
        il_content = json.dumps(objects_dict, indent=2)

        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.writestr(f"objects.json", il_content)

        memory_file.seek(0)

        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f"objects.zip"
        )

    except Exception as e:
        print(f"ERROR: {e}")
        return {"error": str(e)}, 500

# Switch Routes
@app.route('/switches/download', methods=['GET'])
def download_switches_il():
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
        print(f"ERROR: {e}")
        return {"error": str(e)}, 500

# GET all switches for a given object
@app.route('/objects/<int:object_id>/switches', methods=['GET'])
def get_switches_for_object(object_id):
    switches = Switch.query.filter_by(object_id=object_id).all()
    return jsonify([{
        "id": sw.id,
        "name": sw.name,
        "default_action": sw.default_action,
        "until_condition": sw.until_condition
    } for sw in switches]), 200

# CREATE a switch
@app.route('/objects/<int:object_id>/switches', methods=['POST'])
def create_switch(object_id):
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

# Object Routes
@app.route('/objects', methods=['GET'])
def get_objects():
    objects = Object.query.all()
    return jsonify([obj.name for obj in objects]), 200

@app.route('/objects/<string:name>', methods=['GET'])
def get_object(name):
    obj = Object.query.filter_by(name=name).first()
    if obj:
        return jsonify({
            "id": obj.id,
            "name": obj.name,
            "reference": obj.reference,
            "note": obj.note,
            "log_independently": obj.log_independently,
            "log_with_parent": obj.log_with_parent,
            "endianness": obj.endianness,
            "scope": obj.scope,
            "depends_on": [dep.as_dict() for dep in obj.depends_on],
            "fields": [field.as_dict() for field in obj.fields]
        }), 200
    return jsonify({"error": "Object not found"}), 404

@app.route('/objects', methods=['POST'])
def add_object():
    data = request.get_json()
    name = data.get('name')
    reference = data.get('reference')
    note = data.get('note')
    log_independently = data.get('log_independently', False)
    log_with_parent = data.get('log_with_parent', True)
    endianness = data.get('endianness')
    scope = data.get('scope', 'general')
    new_object = Object(
        name=name,
        reference=reference,
        note=note,
        log_independently=log_independently,
        log_with_parent=log_with_parent,
        endianness=endianness,
        scope=scope
    )
    db.session.add(new_object)
    db.session.commit()
    return jsonify({"message": f"Object '{name}' added successfully.", "id": new_object.id}), 201

@app.route('/objects/<string:name>', methods=['DELETE'])
def delete_object(name):
    obj = Object.query.filter_by(name=name).first()
    if obj:
        db.session.delete(obj)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Object not found"}), 404

@app.route('/objects/<string:name>', methods=['PUT'])
def update_object(name):
    data = request.get_json()
    obj = Object.query.filter_by(name=name).first()
    if obj:
        obj.reference = data.get('reference', obj.reference)
        obj.note = data.get('note', obj.note)
        obj.log_independently = data.get('log_independently', obj.log_independently)
        obj.log_with_parent = data.get('log_with_parent', obj.log_with_parent)
        obj.endianness = data.get('endianness', obj.endianness)
        obj.scope = data.get('scope', obj.scope)
        db.session.commit()
        return jsonify({"message": f"Object '{name}' updated successfully."}), 200
    return jsonify({"error": "Object not found"}), 404

# CREATE a field within an object
@app.route('/objects/<int:object_id>/fields', methods=['POST'])
def add_object_field(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_object_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_field = ObjectField(
        object_id=object_id,
        offset=data['offset'],
        name=data['name'],
        description=data.get('description'),
        type=data['type'],
        size=data.get('size'),
        notes=data.get('notes'),
        reference_type=data.get('reference_type'),
        element_type=data.get('element_type'),
        reference_scope=data.get('reference_scope'),
        inputs=data.get('inputs'),
        additional_inputs=data.get('additional_inputs'),
        conditional_fields=data.get('conditional_fields'),
        until_condition=data.get('until_condition')
    )
    db.session.add(new_field)
    db.session.commit()
    return jsonify({"message": "Object field added successfully.", "id": new_field.id}), 201

# POST a dependency
@app.route('/objects/<int:object_id>/dependencies', methods=['POST'])
def add_object_dependency(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_object_dependency_data(data)
    if error_response:
        return jsonify(error_response), error_code

    dep = ObjectDependency(
        object_id=object_id,
        name=data["name"],
        type=data["type"],
        size=data.get("size"),
        reference_type=data.get("reference_type"),
        reference_scope=data.get("reference_scope")
    )
    db.session.add(dep)
    db.session.commit()
    return jsonify({"message": "Object dependency added successfully.", "id": dep.id}), 201

# UPDATE a switch
@app.route('/switches/<int:switch_id>', methods=['PUT'])
def update_switch(switch_id):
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

# DELETE a switch
@app.route('/switches/<int:switch_id>', methods=['DELETE'])
def delete_switch(switch_id):
    switch = Switch.query.get(switch_id)
    if not switch:
        return jsonify({"error": "Switch not found"}), 404

    # Delete the default action (if it exists)
    if switch.default_action:
        db.session.delete(switch.default_action)

    db.session.delete(switch)
    db.session.commit()
    return '', 204

# GET a specific switch
@app.route('/switches/<int:switch_id>', methods=['GET'])
def get_switch(switch_id):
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

# GET dependencies for a switch
@app.route('/switches/<int:switch_id>/dependencies', methods=['GET'])
def get_switch_dependencies(switch_id):
    deps = SwitchDependency.query.filter_by(switch_id=switch_id).all()
    return jsonify([{
        "id": dep.id,
        "name": dep.name,
        "type": dep.type,
        "size": dep.size,
        "reference_type": dep.reference_type,
        "reference_scope": dep.reference_scope
    } for dep in deps]), 200

# DELETE a dependency
@app.route('/switch-dependencies/<int:dep_id>', methods=['DELETE'])
def delete_switch_dependency(dep_id):
    dep = SwitchDependency.query.get(dep_id)
    if not dep:
        return jsonify({"error": "Dependency not found"}), 404
    db.session.delete(dep)
    db.session.commit()
    return '', 204

# GET options for a switch
@app.route('/switches/<int:switch_id>/options', methods=['GET'])
def get_switch_options(switch_id):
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

# POST a switch option
@app.route('/switches/<int:switch_id>/options', methods=['POST'])
def add_switch_option(switch_id):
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

# DELETE a switch option
@app.route('/switch-options/<int:option_id>', methods=['DELETE'])
def delete_switch_option(option_id):
    option = SwitchOption.query.get(option_id)
    if not option:
        return jsonify({"error": "Switch option not found"}), 404
    db.session.delete(option)
    db.session.commit()
    return '', 204


#NEEDS ATTENTION, USING OLD FRAMEWORK
@app.route('/export_data', methods=['GET'])
def export_data():
    all_data = {
        "enums": [enum.name for enum in Enum.query.all()],
        "bitfields": [bitfield.bitfield_name for bitfield in Bitfield.query.all()],
        "objects": [],
        "direct_fields": [],
        "protoports": [protoport.parentprotocol for protoport in Protoport.query.all()],
        "usertypes": [usertype.type_name for usertype in UserType.query.all()],
        "switches": [],
        "offsets": []
    }

    # Add full object details including switches and offsets
    for obj in Object.query.all():
        object_data = {
            "name": obj.name,
            "reference": obj.properties.get("reference") if obj.properties else None,
            "note": obj.properties.get("note") if obj.properties else None,
            "size": obj.properties.get("size") if obj.properties else None,
            "switches": [],
            "offsets": []
        }

        # Add associated switches
        if hasattr(obj, 'switches'):
            for s in obj.switches:
                object_data["switches"].append({
                    "id": s.id,
                    "object_id": s.object_id,
                    "enum_id": s.enum_id,
                    "enum_value": s.enum_value,
                    "target_object_id": s.target_object_id
                })
                all_data["switches"].append(s.id)

        # Add associated offsets
        if hasattr(obj, 'offsets'):
            for o in obj.offsets:
                object_data["offsets"].append({
                    "id": o.id,
                    "object_id": o.object_id,
                    "target_object_id": o.target_object_id
                })
                all_data["offsets"].append(o.id)

        all_data["objects"].append(object_data)

    # Add all direct fields
    for f in DirectField.query.all():
        all_data["direct_fields"].append({
            "id": f.id,
            "reference": f.reference,
            "note": f.note,
            "type": f.type,
            "list_type": f.list_type,
            "size": f.size
        })

    # Export to JSON file
    with open('exported_data.json', 'w') as json_file:
        json.dump(all_data, json_file, indent=4)

    return send_file('exported_data.json', as_attachment=True)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
