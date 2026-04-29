from .base import db


def _enum_value_number(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdecimal():
            return int(stripped)
    return value


enum_value_associations = db.Table(
    'enum_value_associations',
    db.Column('enum_id', db.Integer, db.ForeignKey('enums.id', ondelete='CASCADE'), nullable=False),
    db.Column('enum_value_id', db.Integer, db.ForeignKey('enum_values.id', ondelete='CASCADE'), nullable=False, unique=True),
    db.PrimaryKeyConstraint('enum_id', 'enum_value_id'),
)


class Enum(db.Model):
    """Enumeration type used by objects and bitfields."""
    __tablename__ = 'enums'
    id = db.Column(db.Integer, primary_key=True)
    parser_id = db.Column(db.Integer, db.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True)
    scope_id = db.Column(db.Integer, db.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False)
    name = db.Column(db.String, nullable=False)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    size = db.Column(db.Integer, nullable=False)
    endianness = db.Column(db.String, nullable=True)
    parser = db.relationship('Parser', back_populates='enums')
    values = db.relationship(
        'EnumValue',
        secondary=enum_value_associations,
        lazy=True,
        passive_deletes=True,
    )

    __table_args__ = (
        db.UniqueConstraint('parser_id', 'name', name='_parser_enum_name_uc'),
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
                "enum_id": self.id,
                "scope_id": self.scope_id,
                "enum_name": self.name,
                "enum_reference": self.reference,
                "enum_notes": self.note,
                "enum_size": self.size,
                "enum_endianness": self.endianness,
                "parser_id": self.parser_id,
            }


class EnumValue(db.Model):
    """Single value within an Enum (name/value/log/notes)."""
    __tablename__ = 'enum_values'
    id = db.Column(db.Integer, primary_key=True)
    field_name = db.Column(db.String, nullable=False)
    field_value = db.Column(db.String)
    log_value = db.Column(db.String)
    field_note = db.Column(db.String)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.field_name,
                "value": _enum_value_number(self.field_value),
                "log": self.log_value,
                "notes": self.field_note
            }
        else:
            return {
                "enum_field_id": self.id,
                "enum_field_name": self.field_name,
                "enum_field_value": _enum_value_number(self.field_value),
                "enum_log_value": self.log_value,
                "enum_field_note": self.field_note
            }
