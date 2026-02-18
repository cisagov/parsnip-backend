from .base import db


class Configuration(db.Model):
    """Parser configuration metadata (protocol-level settings)."""
    __tablename__ = 'configurations'
    id = db.Column('configuration_id', db.Integer, primary_key=True)
    parser_name = db.Column(db.String, unique=True, nullable=False)
    entry_point = db.Column(db.String, nullable=False)
    uses_tcp_ip = db.Column('uses_tcp', db.Boolean, nullable=False)
    uses_layer_2 = db.Column(db.Boolean, nullable=False)
    ethernet_protocol_number = db.Column(db.Integer, nullable=True)
    version = db.Column(db.String, nullable=True)
    short_description = db.Column(db.String, nullable=True)
    long_description = db.Column(db.String, nullable=True)
    uses_udp = db.Column(db.Boolean, nullable=False)
    conversion_file = db.Column(db.String, nullable=True)
    signature_file = db.Column(db.String, nullable=True)
    gitignore = db.Column(db.String, nullable=True)
    scope = db.Column(db.ARRAY(db.String), default=['general'])
    user_types = db.relationship('UserType', back_populates='configurations', cascade="all, delete-orphan", lazy=True)
    port_tuples = db.relationship('PortTuple', back_populates='configurations', cascade="all, delete-orphan", lazy=True)
    scopes = db.relationship('Scope', back_populates='configurations', cascade="all, delete-orphan", lazy=True)
    copyright = db.relationship('Copyright', back_populates='configurations', cascade="all, delete-orphan", lazy=True)
    parsers = db.relationship('Parser', back_populates='configuration', lazy=True)

    configuration_id = db.synonym('id')
    uses_tcp = db.synonym('uses_tcp_ip')

    def as_dict(self):
        return {
            "id": self.id,
            "parser_name": self.parser_name,
            "entry_point": self.entry_point,
            "uses_tcp_ip": self.uses_tcp_ip,
            "uses_layer_2": self.uses_layer_2,
            "ethernet_protocol_number": self.ethernet_protocol_number,
            "short_description": self.short_description,
            "long_description": self.long_description,
            "uses_udp": self.uses_udp,
            "conversion_file": self.conversion_file,
            "signature_file": self.signature_file,
            "gitignore": self.gitignore,
            "user_types": [ut.as_dict(custom_keys=False) for ut in self.user_types],
            "port_tuples": [ut.as_dict(custom_keys=False) for ut in self.port_tuples],
            "scope": [ut.as_dict(custom_keys=False) for ut in self.scopes],
            "copyright": [ut.as_dict(custom_keys=False) for ut in self.copyright]
        }


class UserType(db.Model):
    """Custom user-defined data type available within a configuration."""
    __tablename__ = 'user_types'
    id = db.Column('user_type_id', db.Integer, primary_key=True)
    type_name = db.Column(db.String, nullable=False)
    func_name = db.Column('function_name', db.String)
    return_type = db.Column(db.String)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id'))
    configurations = db.relationship('Configuration', back_populates='user_types')

    user_type_id = db.synonym('id')
    function_name = db.synonym('func_name')

    def as_dict(self, custom_keys=False):
        return {
            "id": self.id,
            "type_name": self.type_name,
            "return_type": self.return_type
        }


class PortTuple(db.Model):
    """Protocol/port mapping associated with a configuration."""
    __tablename__ = 'port_tuples'
    id = db.Column('port_tuple_id', db.Integer, primary_key=True)
    protocol = db.Column('tcp_or_udp', db.String, nullable=False)
    port = db.Column('number', db.Integer, nullable=False)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id'))
    configurations = db.relationship('Configuration', back_populates='port_tuples')

    port_tuple_id = db.synonym('id')
    tcp_or_udp = db.synonym('protocol')
    number = db.synonym('port')

    def as_dict(self, custom_keys=False):
        return {
            "id": self.id,
            "protocol": self.protocol,
            "port": self.port
        }


class Scope(db.Model):
    __tablename__ = 'scopes'
    id = db.Column('scope_id', db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id'))
    configurations = db.relationship('Configuration', back_populates='scopes')

    scope_id = db.synonym('id')

    def as_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }


class Copyright(db.Model):
    __tablename__ = "copyright"
    id = db.Column('copyright_id', db.Integer, primary_key=True)
    copyright_holder_name = db.Column(db.String, nullable=False)
    copyright_contact_email = db.Column(db.String, nullable=False)
    license = db.Column(db.String, nullable=False)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id'))
    configurations = db.relationship('Configuration', back_populates='copyright')

    copyright_id = db.synonym('id')

    def as_dict(self):
        return {
            "id": self.id,
            "copyright_holder_name": self.copyright_holder_name,
            "copyright_contact_email": self.copyright_contact_email,
            "license": self.license
        }
