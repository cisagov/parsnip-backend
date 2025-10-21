from .base import db


class Configuration(db.Model):
    """Parser configuration metadata (protocol-level settings).
    """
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
    """Custom user-defined data type available within a configuration."""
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
    """Protocol/port mapping associated with a configuration."""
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
