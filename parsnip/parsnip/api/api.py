from flask import Flask, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
import json

# Initialize Flask app
app = Flask(__name__)

# Set up PostgreSQL database URI (replace with your actual database URI)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:password@localhost/flaskapp'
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

# Helper function to validate and ensure all required fields for Bitfield
def validate_bitfield_data(data):
    required_fields = ["fieldName", "fieldDescription", "fieldNote", "fieldType", "bit", "startingBit", "endingBit", "referenceType"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400
    return None, None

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

# Enums Routes
@app.route('/enums', methods=['GET'])
def get_enums():
    enums = Enum.query.all()
    return jsonify([enum.name for enum in enums]), 200

@app.route('/enums/<string:name>', methods=['GET'])
def get_enum(name):
    enum = Enum.query.filter_by(name=name).first()
    if not enum:
        return jsonify({"error": "Enum not found"}), 404
    return jsonify({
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
    name = data.get('name')
    reference = data.get('reference')
    note = data.get('note')
    scope = data.get('scope')
    size = data.get('size')
    additional_fields = data.get('additional_fields', {})

    new_enum = Enum(
        name=name,
        reference=reference,
        note=note,
        scope=scope,
        size=size,
        additional_fields=additional_fields
    )
    db.session.add(new_enum)
    db.session.commit()
    return jsonify({"message": f"Enum '{name}' added successfully."}), 201

@app.route('/enums/<string:name>', methods=['DELETE'])
def delete_enum(name):
    enum = Enum.query.filter_by(name=name).first()
    if enum:
        db.session.delete(enum)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Enum not found"}), 404

@app.route('/enums/<string:name>', methods=['PUT'])
def update_enum(name):
    data = request.get_json()
    enum = Enum.query.filter_by(name=name).first()

    if enum:
        enum.reference = data.get('reference', enum.reference)
        enum.note = data.get('note', enum.note)
        enum.scope = data.get('scope', enum.scope)
        enum.size = data.get('size', enum.size)
        enum.additional_fields = data.get('additional_fields', enum.additional_fields)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Enum not found"}), 404

# Bitfields Routes
@app.route('/bitfields', methods=['GET'])
def get_bitfields():
    bitfields = Bitfield.query.all()
    return jsonify([bitfield.field_name for bitfield in bitfields]), 200

@app.route('/bitfields/<string:name>', methods=['GET'])
def get_bitfield(name):
    bitfield = Bitfield.query.filter_by(field_name=name).first()
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify({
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

    # Validate the incoming data
    error_response, error_code = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), error_code

    # Add the validated bitfield data to the database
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

@app.route('/bitfields/<string:name>', methods=['DELETE'])
def delete_bitfield(name):
    bitfield = Bitfield.query.filter_by(field_name=name).first()
    if bitfield:
        db.session.delete(bitfield)
        db.session.commit()
        return '', 204
    return jsonify({"error": "Bitfield not found"}), 404

@app.route('/bitfields/<string:name>', methods=['PUT'])
def update_bitfield(name):
    data = request.get_json()
    bitfield = Bitfield.query.filter_by(field_name=name).first()

    # Validate the incoming data
    error_response, error_code = validate_bitfield_data(data)
    if error_response:
        return jsonify(error_response), error_code

    if bitfield:
        bitfield.field_name = data["fieldName"]
        bitfield.field_description = data["fieldDescription"]
        bitfield.field_note = data["fieldNote"]
        bitfield.field_type = data["fieldType"]
        bitfield.bit = data["bit"]
        bitfield.starting_bit = data["startingBit"]
        bitfield.ending_bit = data["endingBit"]
        bitfield.reference_type = data["referenceType"]
        db.session.commit()
        return '', 204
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

# Main route to test the POST and export functionality
@app.route('/')
def index():
    return jsonify({"message": "Welcome to the API! Use the /enums endpoint to add enums."})

# Run the app
if __name__ == '__main__':
    app.run(debug=True)
