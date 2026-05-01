from .base import db


class Parser(db.Model):
    """Parser entity linking parser_name to an optional configuration."""
    __tablename__ = 'parsers'
    id = db.Column('parser_id', db.Integer, primary_key=True)
    parser_name = db.Column(db.String, unique=True, nullable=False)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id'), nullable=True)
    configuration = db.relationship('Configuration', back_populates='parsers')
    enums = db.relationship('Enum', back_populates='parser', cascade="all, delete-orphan", lazy=True)
    objects = db.relationship('Object', back_populates='parser', cascade="all, delete-orphan", lazy=True)
    bitfields = db.relationship('Bitfield', back_populates='parser', cascade="all, delete-orphan", lazy=True)
    switches = db.relationship('Switch', back_populates='parser', cascade="all, delete-orphan", lazy=True)

    parser_id = db.synonym('id')

    def as_dict(self):
        return {
            "id": self.id,
            "parser_name": self.parser_name,
            "configuration_id": self.configuration_id
        }
