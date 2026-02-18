from .base import db


class Enum(db.Model):
    """Enumeration type used by objects and bitfields."""
    __tablename__ = 'enums'
    id = db.Column(db.Integer, primary_key=True)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True)
    name = db.Column(db.String, nullable=False)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    size = db.Column(db.Integer, nullable=False)
    values = db.relationship('EnumValue', backref='enum', cascade="all, delete-orphan", lazy=True)

    __table_args__ = (
        db.UniqueConstraint('configuration_id', 'name', name='_config_enum_name_uc'),
    )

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
    """Single value within an Enum (name/value/log/notes)."""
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
