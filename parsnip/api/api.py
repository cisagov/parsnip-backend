from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import json

# Initialize Flask app
app = Flask(__name__)

# Set up PostgreSQL database URI (replace with your actual database URI)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@db/mydb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Define models for different data structures (enums, bitfields, etc.)
#configuration model
class Configuration(db.Model):
    __tablename__ = 'configurations'
    id = db.Column(db.Integer, primary_key=True)
    parser_name = db.Column(db.String, unique=True, nullable=False)
    entry_point = db.Column(db.String, nullable=False)
    uses_tcp_ip = db.Column(db.Boolean, nullable=False)
    uses_layer_2 = db.Column(db.Boolean, nullable=False)
    ethernet_protocol_number = db.Column(db.Integer, nullable=True)
    port_tuples = db.Column(db.ARRAY(db.String), nullable=True)
    scope = db.Column(db.ARRAY(db.String), default=['general'])

    def as_dict(self):
        return {
            "parser_name": self.parser_name,
            "entry_point": self.entry_point,
            "uses_tcp_ip": self.uses_tcp_ip,
            "uses_layer_2": self.uses_layer_2,
            "ethernet_protocol_number": self.ethernet_protocol_number,
            "port_tuples": self.port_tuples,
            "scope": self.scope
        }

class Enum(db.Model):
    __tablename__ = 'enums'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    scope = db.Column(db.String)
    size = db.Column(db.Integer)
    values = db.relationship('EnumValue', backref='enum', cascade="all, delete-orphan", lazy=True)

class EnumValue(db.Model):
    __tablename__ = 'enum_values'
    id = db.Column(db.Integer, primary_key=True)
    enum_id = db.Column(db.Integer, db.ForeignKey('enums.id'), nullable=False)
    field_name = db.Column(db.String, nullable=False)
    field_value = db.Column(db.String)
    log_value = db.Column(db.String)
    field_note = db.Column(db.String)
    value = db.Column(db.String)

class Bitfield(db.Model):
    __tablename__ = 'bitfields'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    size = db.Column(db.Integer, nullable=False)
    endianness = db.Column(db.String)  # "big" or "little"

    fields = db.relationship('BitfieldField', backref='bitfield', cascade="all, delete-orphan", lazy=True)

class BitfieldField(db.Model):
    __tablename__ = 'bitfield_fields'
    id = db.Column(db.Integer, primary_key=True)
    bitfield_id = db.Column(db.Integer, db.ForeignKey('bitfields.id'), nullable=False)

    field_name = db.Column(db.String, nullable=False)
    field_description = db.Column(db.String)
    field_note = db.Column(db.String)
    field_type = db.Column(db.String, nullable=False)  # must be one of uint, bool, void, enum
    reference_type = db.Column(db.String)

    starting_bit = db.Column(db.Integer, nullable=False)
    ending_bit = db.Column(db.Integer)  # optional if single-bit field

class Object(db.Model):
    __tablename__ = 'objects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    size = db.Column(db.Integer)
    properties = db.Column(db.JSON)

    switches = db.relationship('Switch', backref='object', cascade="all, delete-orphan", lazy=True)
    offsets = db.relationship('Offset', backref='object', cascade="all, delete-orphan", lazy=True)

class DirectField(db.Model):
    __tablename__ = 'direct_fields'
    id = db.Column(db.Integer, primary_key=True)

    reference = db.Column(db.String, nullable=False, unique=True)
    note = db.Column(db.String)
    type = db.Column(db.String, nullable=False)
    list_type = db.Column(db.String)  
    size = db.Column(db.String)       

    object = db.relationship('Object', backref=db.backref('direct_fields', lazy=True, cascade="all, delete-orphan"))

class Switch(db.Model):
    __tablename__ = 'switches'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)  # The owning object
    enum_id = db.Column(db.Integer, db.ForeignKey('enums.id'), nullable=False)  # Which enum the switch is based on
    enum_value_id = db.Column(db.Integer, db.ForeignKey('enum_values.id'), nullable=False)  # Specific value used
    target_object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)  # Where this enum value maps to

    # Relationships for easier joins
    enum = db.relationship('Enum', foreign_keys=[enum_id])
    enum_value = db.relationship('EnumValue', foreign_keys=[enum_value_id])
    target_object = db.relationship('Object', foreign_keys=[target_object_id], lazy=True)

class Protoport(db.Model):
    __tablename__ = 'protoports'
    id = db.Column(db.Integer, primary_key=True)
    parentprotocol = db.Column(db.String, nullable=False)
    portnum = db.Column(db.Integer)

class Offset(db.Model):
    __tablename__ = 'offsets'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)
    target_object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)

    target_object = db.relationship('Object', foreign_keys=[target_object_id], lazy=True)

class UserType(db.Model):
    __tablename__ = 'usertypes'
    id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String, nullable=False, unique=True)
    func_name = db.Column(db.String)
    return_type = db.Column(db.String)

#initialize database
with app.app_context():
    db.create_all()

# validation functions
def validate_bitfield_data(data):
    required_fields = ["fieldName", "fieldDescription", "fieldNote", "fieldType", "bit", "startingBit", "endingBit", "referenceType"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('fieldName'), str):
        return {"error": "'fieldName' must be a string"}, 400
    if not isinstance(data.get('fieldDescription'), str):
        return {"error": "'fieldDescription' must be a string"}, 400
    if not isinstance(data.get('fieldNote'), str):
        return {"error": "'fieldNote' must be a string"}, 400
    if not isinstance(data.get('fieldType'), str):
        return {"error": "'fieldType' must be a string"}, 400
    if not isinstance(data.get('bit'), int):
        return {"error": "'bit' must be an integer"}, 400
    if not isinstance(data.get('startingBit'), int):
        return {"error": "'startingBit' must be an integer"}, 400
    if not isinstance(data.get('endingBit'), int):
        return {"error": "'endingBit' must be an integer"}, 400
    if not isinstance(data.get('referenceType'), str):
        return {"error": "'referenceType' must be a string"}, 400

    # Validate bitwise range (this logic ensures bits are not inverted)
    if data['startingBit'] > data['endingBit']:
        return {"error": "'startingBit' cannot be greater than 'endingBit'"}, 400

    return None, None

def validate_enum_data(data):
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data.get('reference', ''), str):  
        return {"error": "'reference' must be a string if provided"}, 400
    if not isinstance(data.get('note', ''), str):  
        return {"error": "'note' must be a string if provided"}, 400
    if not isinstance(data.get('scope', ''), str):  
        return {"error": "'scope' must be a string if provided"}, 400
    if not isinstance(data.get('size', 0), int) or data.get('size', 0) < 0:
        return {"error": "'size' must be a non-negative integer"}, 400
    if not isinstance(data.get('additional_fields', {}), dict):  
        return {"error": "'additional_fields' must be a dictionary if provided"}, 400

    return None, None

def validate_enum_value_data(data):
    required_fields = ["fieldName"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('fieldName'), str):
        return {"error": "'fieldName' must be a string"}, 400

    return None, None

def validate_object_data(data):
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data.get('properties', {}), dict):  
        return {"error": "'properties' must be a dictionary"}, 400

    return None, None

def validate_direct_field_data(data):
    required = ["reference", "type"]
    missing = [field for field in required if field not in data]
    if missing:
        return {"error": f"Missing fields: {', '.join(missing)}"}, 400

    if not isinstance(data["reference"], str):
        return {"error": "'reference' must be a string"}, 400
    if not isinstance(data["type"], str):
        return {"error": "'type' must be a string"}, 400
    if "note" in data and not isinstance(data["note"], str):
        return {"error": "'note' must be a string"}, 400
    if "listType" in data and not isinstance(data["listType"], str):
        return {"error": "'listType' must be a string"}, 400
    if "size" in data and not isinstance(data["size"], str):
        return {"error": "'size' must be a string"}, 400

    return None, None

def validate_switch_data(data):
    required = ["enumId", "enumValueId", "targetObjectId"]
    missing = [field for field in required if field not in data]
    if missing:
        return {"error": f"Missing fields: {', '.join(missing)}"}, 400
    return None, None

def validate_offset_data(data):
    if "targetObjectId" not in data:
        return {"error": "Missing required field: targetObjectId"}, 400
    return None, None

def validate_usertype_data(data):
    required_fields = ["typeName"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('typeName'), str):
        return {"error": "'typeName' must be a string"}, 400
    if data.get('funcName') and not isinstance(data.get('funcName'), str):
        return {"error": "'funcName' must be a string if provided"}, 400
    if data.get('returnType') and not isinstance(data.get('returnType'), str):
        return {"error": "'returnType' must be a string if provided"}, 400

    return None, None

def validate_protoport_data(data):
    required_fields = ["parentProtocol", "portNum"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('parentProtocol'), str):
        return {"error": "'parentProtocol' must be a string"}, 400
    if not isinstance(data.get('portNum'), int):
        return {"error": "'portNum' must be an integer"}, 400

    return None, None

VALID_FIELD_TYPES = {"uint", "bool", "void", "enum"}

def validate_bitfield_field_data(data):
    required = ["fieldName", "fieldType", "startingBit"]
    missing = [f for f in required if f not in data]
    if missing:
        return {"error": f"Missing fields: {', '.join(missing)}"}, 400

    if data["fieldType"] not in VALID_FIELD_TYPES:
        return {"error": f"Invalid fieldType: {data['fieldType']}"}, 400

    if data["fieldType"] == "enum" and not data.get("referenceType"):
        return {"error": "'referenceType' is required for enum fieldType"}, 400

    if "endingBit" in data and data["startingBit"] > data["endingBit"]:
        return {"error": "'startingBit' cannot be greater than 'endingBit'"}, 400

    return None, None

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
            port_tuples=[],
            scope=["general"]
        )
        db.session.add(config)
        db.session.commit()
    return jsonify(config.as_dict()), 200

#edit config route
@app.route('/configurations/<string:parser_name>', methods=['PUT'])
def update_configuration(parser_name):
    data = request.get_json()
    config = Configuration.query.filter_by(parser_name=parser_name).first()
    if not config:
        return jsonify({"error": "Configuration not found"}), 404

    # Validate exclusive TCP/IP vs Layer 2
    if data.get('uses_tcp_ip') and data.get('uses_layer_2'):
        return jsonify({"error": "Cannot set both 'uses_tcp_ip' and 'uses_layer_2' to true."}), 400

    config.entry_point = data.get('entry_point', config.entry_point)
    config.uses_tcp_ip = data.get('uses_tcp_ip', config.uses_tcp_ip)
    config.uses_layer_2 = data.get('uses_layer_2', config.uses_layer_2)
    config.ethernet_protocol_number = data.get('ethernet_protocol_number', config.ethernet_protocol_number)
    config.port_tuples = data.get('port_tuples', config.port_tuples)
    config.scope = data.get('scope', config.scope)

    db.session.commit()
    return jsonify({"message": "Configuration updated."}), 200

# Protoport Routes
@app.route('/protoports', methods=['GET'])
def get_protoports():
    protoports = Protoport.query.all()
    return jsonify([protoport.parentprotocol for protoport in protoports]), 200

@app.route('/protoports/<string:parentprotocol>', methods=['GET'])
def get_protoport(parentprotocol):
    protoport = Protoport.query.filter_by(parentprotocol=parentprotocol).first()
    if not protoport:
        return jsonify({"error": "Protoport not found"}), 404
    return jsonify({
        "parentprotocol": protoport.parentprotocol,
        "portnum": protoport.portnum
    }), 200

@app.route('/protoports', methods=['POST'])
def add_protoport():
    data = request.get_json()

    error_response, error_code = validate_protoport_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_protoport = Protoport(
        parentprotocol=data["parentProtocol"],
        portnum=data["portNum"]
    )
    db.session.add(new_protoport)
    db.session.commit()
    return jsonify({"message": f"Protoport '{data['parentProtocol']}' added successfully."}), 201

@app.route('/protoports/<string:parentprotocol>', methods=['DELETE'])
def delete_protoport(parentprotocol):
    protoport = Protoport.query.filter_by(parentprotocol=parentprotocol).first()
    if protoport:
        db.session.delete(protoport)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Protoport not found"}), 404

@app.route('/protoports/<string:parentprotocol>', methods=['PUT'])
def update_protoport(parentprotocol):
    data = request.get_json()
    protoport = Protoport.query.filter_by(parentprotocol=parentprotocol).first()

    error_response, error_code = validate_protoport_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if protoport:
        protoport.parentprotocol = data["parentProtocol"]
        protoport.portnum = data["portNum"]
        db.session.commit()
        return '', 204
    return jsonify({"error": "Protoport not found"}), 404

# UserType Routes
@app.route('/usertypes', methods=['GET'])
def get_usertypes():
    usertypes = UserType.query.all()
    return jsonify([usertype.type_name for usertype in usertypes]), 200

@app.route('/usertypes/<string:type_name>', methods=['GET'])
def get_usertype(type_name):
    usertype = UserType.query.filter_by(type_name=type_name).first()
    if not usertype:
        return jsonify({"error": "UserType not found"}), 404
    return jsonify({
        "type_name": usertype.type_name,
        "func_name": usertype.func_name,
        "return_type": usertype.return_type
    }), 200

@app.route('/usertypes', methods=['POST'])
def add_usertype():
    data = request.get_json()

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_usertype = UserType(
        type_name=data["typeName"],
        func_name=data.get("funcName"),
        return_type=data.get("returnType")
    )
    db.session.add(new_usertype)
    db.session.commit()
    return jsonify({"message": f"UserType '{data['typeName']}' added successfully."}), 201

@app.route('/usertypes/<string:type_name>', methods=['DELETE'])
def delete_usertype(type_name):
    usertype = UserType.query.filter_by(type_name=type_name).first()
    if usertype:
        db.session.delete(usertype)
        db.session.commit()
        return '', 204
    return jsonify({"error": "UserType not found"}), 404

@app.route('/usertypes/<string:type_name>', methods=['PUT'])
def update_usertype(type_name):
    data = request.get_json()
    usertype = UserType.query.filter_by(type_name=type_name).first()

    error_response, error_code = validate_usertype_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if usertype:
        usertype.type_name = data["typeName"]
        usertype.func_name = data.get("funcName", usertype.func_name)
        usertype.return_type = data.get("returnType", usertype.return_type)
        db.session.commit()
        return '', 204
    return jsonify({"error": "UserType not found"}), 404

# Enum Routes
@app.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify([{
        "id": enum.id,
        "name": enum.name,
        "reference": enum.reference,
        "note": enum.note,
        "scope": enum.scope,
        "size": enum.size,
        "additional_fields": enum.additional_fields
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
        "scope": enum.scope,
        "size": enum.size,
        "additional_fields": enum.additional_fields,
        "values": [{
            "id": val.id,
            "field_name": val.field_name,
            "field_value": val.field_value,
            "log_value": val.log_value,
            "field_note": val.field_note,
            "value": val.value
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
        scope=data.get("scope"),
        size=data.get("size", 0),
        additional_fields=data.get("additional_fields", {})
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
        enum.scope = data.get("scope", enum.scope)
        enum.size = data.get("size", enum.size)
        enum.additional_fields = data.get("additional_fields", enum.additional_fields)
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
        "value": val.value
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
        field_name=data["fieldName"],
        field_value=data.get("fieldValue"),
        log_value=data.get("logValue"),
        field_note=data.get("fieldNote"),
        value=data.get("value")
    )
    db.session.add(new_value)
    db.session.commit()
    return jsonify({"message": "Enum value added successfully.", "id": new_value.id}), 201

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
        "value": val.value,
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

    val.field_name = data.get("fieldName", val.field_name)
    val.field_value = data.get("fieldValue", val.field_value)
    val.log_value = data.get("logValue", val.log_value)
    val.field_note = data.get("fieldNote", val.field_note)
    val.value = data.get("value", val.value)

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
@app.route('/bitfields', methods=['GET'])
def get_bitfields():
    bitfields = Bitfield.query.all()
    return jsonify([{
        "id": bitfield.id,
        "field_name": bitfield.field_name,
        "field_description": bitfield.field_description,
        "field_note": bitfield.field_note,
        "field_type": bitfield.field_type,
        "bit": bitfield.bit,
        "starting_bit": bitfield.starting_bit,
        "ending_bit": bitfield.ending_bit,
        "reference_type": bitfield.reference_type
    } for bitfield in bitfields]), 200

@app.route('/bitfields/<int:id>', methods=['GET'])
def get_bitfield(id):
    bitfield = Bitfield.query.filter_by(id=id).first()
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify({
        "id": bitfield.id,
        "field_name": bitfield.field_name,
        "field_description": bitfield.field_description,
        "field_note": bitfield.field_note,
        "field_type": bitfield.field_type,
        "bit": bitfield.bit,
        "starting_bit": bitfield.starting_bit,
        "ending_bit": bitfield.ending_bit,
        "reference_type": bitfield.reference_type
    }), 200

@app.route('/bitfields', methods=['POST'])
def add_bitfield():
    data = request.get_json()

    error_response, error_code = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_bitfield = Bitfield(
        field_name=data["fieldName"],
        field_description=data["fieldDescription"],
        field_note=data["fieldNote"],
        field_type=data["fieldType"],
        bit=data["bit"],
        starting_bit=data["startingBit"],
        ending_bit=data["endingBit"],
        reference_type=data["referenceType"]
    )
    db.session.add(new_bitfield)
    db.session.commit()
    return jsonify({"message": f"Bitfield '{data['fieldName']}' added successfully."}), 201

@app.route('/bitfields/<int:id>', methods=['DELETE'])
def delete_bitfield(id):
    bitfield = Bitfield.query.filter_by(id=id).first()
    if bitfield:
        db.session.delete(bitfield)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Bitfield not found"}), 404

@app.route('/bitfields/<int:id>', methods=['PUT'])
def update_bitfield(id):
    data = request.get_json()
    bitfield = Bitfield.query.filter_by(id=id).first()

    error_response, error_code = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if bitfield:
        bitfield.field_name = data.get("fieldName", bitfield.field_name)
        bitfield.field_description = data.get("fieldDescription", bitfield.field_description)
        bitfield.field_note = data.get("fieldNote", bitfield.field_note)
        bitfield.field_type = data.get("fieldType", bitfield.field_type)
        bitfield.bit = data.get("bit", bitfield.bit)
        bitfield.starting_bit = data.get("startingBit", bitfield.starting_bit)
        bitfield.ending_bit = data.get("endingBit", bitfield.ending_bit)
        bitfield.reference_type = data.get("referenceType", bitfield.reference_type)
        db.session.commit()
        return jsonify({"message": "Bitfield updated successfully."}), 200
    return jsonify({"error": "Bitfield not found"}), 404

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
        "starting_bit": f.starting_bit,
        "ending_bit": f.ending_bit
    } for f in bitfield.fields]), 200

@app.route('/bitfields/<int:bitfield_id>/fields', methods=['POST'])
def add_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_field = BitfieldField(
        bitfield_id=bitfield_id,
        field_name=data["fieldName"],
        field_description=data.get("fieldDescription"),
        field_note=data.get("fieldNote"),
        field_type=data["fieldType"],
        reference_type=data.get("referenceType"),
        starting_bit=data["startingBit"],
        ending_bit=data.get("endingBit")
    )

    db.session.add(new_field)
    db.session.commit()
    return jsonify({"message": "Bitfield field added", "id": new_field.id}), 201

@app.route('/bitfield-fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_bitfield_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    field.field_name = data["fieldName"]
    field.field_description = data.get("fieldDescription")
    field.field_note = data.get("fieldNote")
    field.field_type = data["fieldType"]
    field.reference_type = data.get("referenceType")
    field.starting_bit = data["startingBit"]
    field.ending_bit = data.get("endingBit")

    db.session.commit()
    return jsonify({"message": "Bitfield field updated"}), 200

@app.route('/bitfield-fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    db.session.delete(field)
    db.session.commit()
    return '', 204


# Objects Routes
@app.route('/objects', methods=['GET'])
def get_objects():
    objects = Object.query.all()
    return jsonify([obj.name for obj in objects]), 200

@app.route('/objects/<string:name>', methods=['GET'])
def get_object(name):
    obj = Object.query.filter_by(name=name).first()
    if obj:
        return jsonify({
            "name": obj.name,
            "properties": obj.properties
        }), 200
    return jsonify({"error": "Object not found"}), 404

@app.route('/objects', methods=['POST'])
def add_object():
    data = request.get_json()
    name = data.get('name')
    properties = data.get('properties')
    new_object = Object(name=name, properties=properties)
    db.session.add(new_object)
    db.session.commit()
    return '', 201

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
    new_properties = data.get('properties')
    obj = Object.query.filter_by(name=name).first()
    if obj:
        obj.properties = new_properties
        db.session.commit()
        return '', 204
    return jsonify({"error": "Object not found"}), 404

#object routes with switches
@app.route('/objects/<int:object_id>/switches', methods=['POST'])
def add_switch(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_switch_data(data)
    if error_response:
        return jsonify(error_response), error_code

    switch = Switch(
        object_id=object_id,
        enum_id=data["enumId"],
        enum_value_id=data["enumValueId"],
        target_object_id=data["targetObjectId"]
    )
    db.session.add(switch)
    db.session.commit()

    return jsonify({"message": "Switch added successfully", "switch_id": switch.id}), 201

@app.route('/direct-fields', methods=['GET'])
def get_all_direct_fields():
    fields = DirectField.query.all()
    return jsonify([{
        "id": f.id,
        "reference": f.reference,
        "note": f.note,
        "type": f.type,
        "list_type": f.list_type,
        "size": f.size
    } for f in fields]), 200

@app.route('/direct-fields/<int:field_id>', methods=['GET'])
def get_direct_field(field_id):
    f = DirectField.query.get(field_id)
    if not f:
        return jsonify({"error": "Direct field not found"}), 404
    return jsonify({
        "id": f.id,
        "reference": f.reference,
        "note": f.note,
        "type": f.type,
        "list_type": f.list_type,
        "size": f.size
    }), 200

@app.route('/direct-fields', methods=['POST'])
def create_direct_field():
    data = request.get_json()
    error_response, error_code = validate_direct_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    new_field = DirectField(
        reference=data["reference"],
        note=data.get("note"),
        type=data["type"],
        list_type=data.get("listType"),
        size=data.get("size")
    )
    db.session.add(new_field)
    db.session.commit()
    return jsonify({"message": "Direct field created", "field_id": new_field.id}), 201

@app.route('/direct-fields/<int:field_id>', methods=['PUT'])
def update_direct_field(field_id):
    f = DirectField.query.get(field_id)
    if not f:
        return jsonify({"error": "Direct field not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_direct_field_data(data)
    if error_response:
        return jsonify(error_response), error_code

    f.reference = data["reference"]
    f.note = data.get("note")
    f.type = data["type"]
    f.list_type = data.get("listType")
    f.size = data.get("size")
    db.session.commit()

    return jsonify({"message": "Direct field updated"}), 200

@app.route('/direct-fields/<int:field_id>', methods=['DELETE'])
def delete_direct_field(field_id):
    f = DirectField.query.get(field_id)
    if not f:
        return jsonify({"error": "Direct field not found"}), 404
    db.session.delete(f)
    db.session.commit()
    return '', 204

@app.route('/objects/<int:object_id>/switches', methods=['GET'])
def get_switches_for_object(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    return jsonify([{
        "id": sw.id,
        "enum_id": sw.enum_id,
        "enum_value_id": sw.enum_value_id,
        "target_object_id": sw.target_object_id,
        "enum_name": sw.enum.name,
        "enum_value": sw.enum_value.value,
        "target_object_name": sw.target_object.name
    } for sw in obj.switches]), 200

@app.route('/objects/<int:object_id>/offsets', methods=['POST'])
def add_offset(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    data = request.get_json()
    error_response, error_code = validate_offset_data(data)
    if error_response:
        return jsonify(error_response), error_code

    target_obj = Object.query.get(data["targetObjectId"])
    if not target_obj:
        return jsonify({"error": "Target object not found"}), 404

    new_offset = Offset(object_id=object_id, target_object_id=data["targetObjectId"])
    db.session.add(new_offset)
    db.session.commit()

    return jsonify({"message": "Offset added successfully", "offset_id": new_offset.id}), 201

@app.route('/objects/<int:object_id>/offsets', methods=['GET'])
def get_offsets_for_object(object_id):
    obj = Object.query.get(object_id)
    if not obj:
        return jsonify({"error": "Object not found"}), 404

    return jsonify([{
        "id": off.id,
        "target_object_id": off.target_object_id,
        "target_object_name": off.target_object.name
    } for off in obj.offsets]), 200

@app.route('/offsets/<int:offset_id>', methods=['DELETE'])
def delete_offset(offset_id):
    offset = Offset.query.get(offset_id)
    if not offset:
        return jsonify({"error": "Offset not found"}), 404

    db.session.delete(offset)
    db.session.commit()
    return '', 204

@app.route('/export_data', methods=['GET'])
def export_data():
    all_data = {
        "enums": [enum.name for enum in Enum.query.all()],
        "bitfields": [bitfield.field_name for bitfield in Bitfield.query.all()],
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
    app.run(debug=True)
