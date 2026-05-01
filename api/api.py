from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from models import db
from blueprints.enums import enums_bp
from blueprints.bitfields import bitfields_bp
from blueprints.objects import objects_bp
from blueprints.switches import switches_bp
from blueprints.parsers import parsers_bp
from blueprints.configuration_associations import configuration_assoc_bp
from blueprints.dependencies import dependencies_bp


def create_app(config_object=Config):
    app = Flask(__name__)
    app.name = 'Parsnip'
    app.config.from_object(config_object)

    cors_origins = app.config.get("CORS_ORIGINS")
    if cors_origins:
        origins = [origin.strip() for origin in cors_origins.split(',') if origin.strip()]
        CORS(app, resources={r"/*": {"origins": origins}})

    db.init_app(app)

    app.register_blueprint(enums_bp)
    app.register_blueprint(bitfields_bp)
    app.register_blueprint(objects_bp)
    app.register_blueprint(switches_bp)
    app.register_blueprint(parsers_bp)
    app.register_blueprint(configuration_assoc_bp)
    app.register_blueprint(dependencies_bp)

    @app.route('/', methods=['GET'])
    def index():
        """Simple index for humans: points to useful endpoints."""
        return jsonify({
            "message": "Parsnip Parser Backend API",
            "try": [
                "/enums",
                "/enum_values",
                "/bitfields",
                "/objects",
                "/switches",
                "/switch_options",
                "/switch_actions",
                "/dependencies",
                "/parsers",
                "/port_tuples",
                "/scopes",
                "/user_types",
                "/copyright_entries",
            ],
        }), 200

    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint."""
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
