from .base import db


bitfield_field_associations = db.Table(
    'bitfield_field_associations',
    db.Column('bitfield_id', db.Integer, db.ForeignKey('bitfields.id', ondelete='CASCADE'), nullable=False),
    db.Column('bitfield_field_id', db.Integer, db.ForeignKey('bitfield_fields.id', ondelete='CASCADE'), nullable=False, unique=True),
    db.PrimaryKeyConstraint('bitfield_id', 'bitfield_field_id'),
)


class Bitfield(db.Model):
    """Bitfield model (bit-level structure) scoped to a parser."""
    __tablename__ = 'bitfields'
    id = db.Column(db.Integer, primary_key=True)
    parser_id = db.Column(db.Integer, db.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True)
    scope_id = db.Column(db.Integer, db.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False)
    parser = db.relationship('Parser', back_populates='bitfields')
    bitfield_name = db.Column(db.String, nullable=False)
    bitfield_reference = db.Column(db.String, nullable=True)
    bitfield_note = db.Column(db.String, nullable=True)
    bitfield_size = db.Column(db.Integer, nullable=False)
    endianness = db.Column(db.String, nullable=True)
    fields = db.relationship(
        "BitfieldField",
        secondary=bitfield_field_associations,
        lazy=True,
        passive_deletes=True,
    )

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.bitfield_name,
                "reference": self.bitfield_reference,
                "notes": self.bitfield_note,
                "size": self.bitfield_size,
                "fields": [ut.as_dict(custom_keys=True) for ut in self.fields],
                "referenceCount": sum(1 for ut in self.fields if ut.reference_type is not None)
            }
        else:
            return {
                "id": self.id,
                "scope_id": self.scope_id,
                "bitfield_name": self.bitfield_name,
                "bitfield_reference": self.bitfield_reference,
                "bitfield_note": self.bitfield_note,
                "bitfield_size": self.bitfield_size,
                "endianness": self.endianness,
                "fields": [ut.as_dict(custom_keys=False) for ut in self.fields]
            }


class BitfieldField(db.Model):
    """Field within a Bitfield (single bit or contiguous range).

    Preferred API input uses starting_bit/ending_bit; server computes bit_range.
    """
    __tablename__ = 'bitfield_fields'
    id = db.Column(db.Integer, primary_key=True)
    field_name = db.Column(db.String, nullable=False)
    field_description = db.Column(db.String, nullable=True)
    field_note = db.Column(db.String, nullable=True)
    field_type = db.Column(db.String, nullable=False)
    reference_type = db.Column(db.String, nullable=True)
    bit_range = db.Column(db.String, nullable=True)
    starting_bit = db.Column(db.Integer, nullable=False)
    ending_bit = db.Column(db.Integer, nullable=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            data = {
                "name": self.field_name,
                "description": self.field_description,
                "notes": self.field_note,
                "type": self.field_type,
                "referenceType": self.reference_type,
                "bits": self.bit_range
            }
            return data
        else:
            return {
                "id": self.id,
                "field_name": self.field_name,
                "field_description": self.field_description,
                "field_note": self.field_note,
                "field_type": self.field_type,
                "reference_type": self.reference_type,
                "starting_bit": self.starting_bit,
                "ending_bit": self.ending_bit
            }
