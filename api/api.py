from flask import Flask, jsonify, send_file
from flask_cors import CORS
import json

from models import db, Enum, Bitfield, Object, UserType
from blueprints.configurations import configurations_bp
from blueprints.enums import enums_bp
from blueprints.bitfields import bitfields_bp
from blueprints.objects import objects_bp
from blueprints.switches import switches_bp

app = Flask(__name__)
app.name = 'Parsnip'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@db:5432/mydb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Enable CORS for Angular development
CORS(app, resources={r"/*": {"origins": "http://localhost:4200"}})

db.init_app(app)

with app.app_context():
    db.create_all()

app.register_blueprint(configurations_bp)
app.register_blueprint(enums_bp)
app.register_blueprint(bitfields_bp)
app.register_blueprint(objects_bp)
app.register_blueprint(switches_bp)

@app.route('/', methods=['GET'])
def index():
    """Simple index for humans: points to useful endpoints."""
    return jsonify({
        "message": "Parsnip Parser Backend API",
        "try": [
            "/configurations",
            "/enums",
            "/bitfields",
            "/objects",
            "/switches"
        ],
    }), 200

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200

@app.route('/export_data', methods=['GET'])
def export_data():
    all_data = {
        "enums": [enum.name for enum in Enum.query.all()],
        "bitfields": [bitfield.bitfield_name for bitfield in Bitfield.query.all()],
        "objects": [],
        "direct_fields": [],
        "usertypes": [usertype.type_name for usertype in UserType.query.all()],
        "switches": [],
        "offsets": []
    }

    # Add full object details including switches and offsets
    for obj in Object.query.all():
        object_data = {
            "name": obj.name,
            "reference": obj.reference,
            "note": obj.note,
            "switches": [],
            "offsets": []
        }
        all_data["objects"].append(object_data)

    # Export to JSON file
    with open('exported_data.json', 'w') as json_file:
        json.dump(all_data, json_file, indent=4)

    return send_file('exported_data.json', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
