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
class Enum(db.Model):
    __tablename__ = 'enums'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    scope = db.Column(db.String)
    size = db.Column(db.Integer)
    additional_fields = db.Column(db.JSON)

class Bitfield(db.Model):
    __tablename__ = 'bitfields'
    id = db.Column(db.Integer, primary_key=True)
    field_name = db.Column(db.String, nullable=False, unique=True)
    field_description = db.Column(db.String)
    field_note = db.Column(db.String)
    field_type = db.Column(db.String)
    bit = db.Column(db.Integer)
    starting_bit = db.Column(db.Integer)
    ending_bit = db.Column(db.Integer)
    reference_type = db.Column(db.String)

class Object(db.Model):
    __tablename__ = 'objects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    properties = db.Column(db.JSON)

class Protoport(db.Model):
    __tablename__ = 'protoports'
    id = db.Column(db.Integer, primary_key=True)
    parentprotocol = db.Column(db.String, nullable=False)
    portnum = db.Column(db.Integer)

class UserType(db.Model):
    __tablename__ = 'usertypes'
    id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String, nullable=False, unique=True)
    func_name = db.Column(db.String)
    return_type = db.Column(db.String)

# Create all tables (run this once to initialize the database)
with app.app_context():
    db.create_all()

# Helper functions for validation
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

def validate_object_data(data):
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data.get('properties', {}), dict):  
        return {"error": "'properties' must be a dictionary"}, 400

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
    enum = Enum.query.filter_by(id=id).first()
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify({
        "id": enum.id,
        "name": enum.name,
        "reference": enum.reference,
        "note": enum.note,
        "scope": enum.scope,
        "size": enum.size,
        "additional_fields": enum.additional_fields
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

# Function to export all data as a JSON file
@app.route('/export_data', methods=['GET'])
def export_data():
    # Export data from the database
    all_data = {
        "enums": [enum.name for enum in Enum.query.all()],
        "bitfields": [bitfield.field_name for bitfield in Bitfield.query.all()],
        "objects": [obj.name for obj in Object.query.all()],
        "choices": [],  # Add similar queries for other data structures if necessary
        "parser_settings": [],
        "protoports": [protoport.parentprotocol for protoport in Protoport.query.all()],
        "usertypes": [usertype.type_name for usertype in UserType.query.all()]
    }
   
    # Debugging: Print the current data to the console
    print("Exporting Data:", all_data)
   
    # Convert the dictionary to JSON string and write to a file
    with open('exported_data.json', 'w') as json_file:
        json.dump(all_data, json_file, indent=4)
   
    # Send the file to the client as an attachment
    return send_file('exported_data.json', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
