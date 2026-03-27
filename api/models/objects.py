from .base import db


class Object(db.Model):
    """Protocol object (message structure) with fields and dependencies, scoped to a parser."""
    __tablename__ = 'objects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    reference = db.Column(db.String)
    parser_id = db.Column(db.Integer, db.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True)
    scope_id = db.Column(db.Integer, db.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False)
    parser = db.relationship('Parser', back_populates='objects')
    note = db.Column(db.String)
    log_independently = db.Column(db.Boolean, default=False, nullable=False)
    log_with_parent = db.Column(db.Boolean, default=True, nullable=False)
    endianness = db.Column(db.String)
    fields = db.relationship('ObjectField', backref='object', cascade="all, delete-orphan", lazy=True)
    depends_on = db.relationship(
        'Dependency',
        secondary='object_dependency_associations',
        back_populates='objects',
        lazy=True,
        passive_deletes=True,
    )

    __table_args__ = (
        db.UniqueConstraint('parser_id', 'name', name='_parser_object_name_uc'),
    )

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.name,
                "reference": self.reference,
                "notes": self.note,
                "log_independently": self.log_independently,
                "log_with_parent": self.log_with_parent,
                "endianness": self.endianness,
                "scope_id": self.scope_id,
                "depends_on": [dep.as_dict(custom_keys=True) for dep in self.depends_on],
                "Fields": [field.as_dict(custom_keys=True) for field in self.fields]
            }
        else:
            return {
                "id": self.id,
                "name": self.name,
                "reference": self.reference,
                "note": self.note,
                "log_independently": self.log_independently,
                "log_with_parent": self.log_with_parent,
                "endianness": self.endianness,
                "scope_id": self.scope_id,
                "depends_on": [dep.as_dict() for dep in self.depends_on],
                "fields": [field.as_dict() for field in self.fields]
            }


class ObjectField(db.Model):
    """Field within an Object (byte-offset based with optional references)."""
    __tablename__ = 'object_fields'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True)
    offset = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    type = db.Column(db.String, nullable=False)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    endianness = db.Column(db.String)
    inputs = db.Column(db.JSON)
    additional_inputs = db.Column(db.JSON)
    until_condition = db.Column(db.JSON)
    conditional_fields = db.relationship('ConditionalField', back_populates='object_field', lazy=True)
    until_conditionals = db.relationship('UntilConditional', back_populates='object_field', lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "offset": self.offset,
                "name": self.name,
                "description": self.description,
                "type": self.type,
                "size": self.size,
                "notes": self.notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "endianness": self.endianness,
                "inputs": self.inputs,
                "additional_inputs": self.additional_inputs,
                "conditional_fields": self.conditional_fields,
                "until_condition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "object_id": self.object_id,
                "offset": self.offset,
                "name": self.name,
                "description": self.description,
                "type": self.type,
                "size": self.size,
                "notes": self.notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "endianness": self.endianness,
                "inputs": self.inputs,
                "additional_inputs": self.additional_inputs,
                "conditional_fields": self.conditional_fields,
                "until_condition": self.until_condition
            }


class ConditionalField(db.Model):
    """An optional calculation to determine if a field exists."""
    __tablename__ = 'conditional_fields'
    id = db.Column(db.Integer, primary_key=True)
    conditional_type = db.Column(db.String)
    conditional_and = db.Column(db.Boolean)
    conditional_or = db.Column(db.Boolean)
    object_field_id = db.Column(db.Integer, db.ForeignKey('object_fields.id', ondelete='CASCADE'))
    object_field = db.relationship('ObjectField', back_populates='conditional_fields')
    conditional_tuples = db.relationship('ConditionalTuple', back_populates='conditional_field', lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "conditional_and": self.conditional_and,
                "conditional_or": self.conditional_or,
                "conditional_tuples": [t.id for t in self.conditional_tuples],
            }
        else:
            return {
                "id": self.id,
                "conditional_and": self.conditional_and,
                "conditional_or": self.conditional_or,
                "conditional_tuples": [t.id for t in self.conditional_tuples],
            }


class ConditionalTuple(db.Model):
    """A calculation used in the conditional."""
    __tablename__ = 'conditional_tuples'
    id = db.Column(db.Integer, primary_key=True)
    indicator = db.Column(db.String)
    operator = db.Column(db.String)
    value = db.Column(db.Integer)
    conditional_field_id = db.Column(
        db.Integer,
        db.ForeignKey('conditional_fields.id', ondelete='CASCADE'),
        nullable=True,
    )
    conditional_field = db.relationship('ConditionalField', back_populates='conditional_tuples')

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "indicator": self.indicator,
                "operator": self.operator,
                "value": self.value,
            }
        else:
            return {
                "id": self.id,
                "indicator": self.indicator,
                "operator": self.operator,
                "value": self.value,
                "conditional_field_id": self.conditional_field_id,
            }


class UntilConditional(db.Model):
    """Used to indicate the size of bytes or list objects."""
    __tablename__ = 'until_conditionals'
    id = db.Column(db.Integer, primary_key=True)
    condition_type = db.Column(db.String)
    indicator = db.Column(db.String)
    minus = db.Column(db.Integer)
    object_field_id = db.Column(
        db.Integer,
        db.ForeignKey('object_fields.id', ondelete='CASCADE'),
        nullable=True,
    )
    object_field = db.relationship('ObjectField', back_populates='until_conditionals')

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "condition_type": self.condition_type,
                "indicator": self.indicator,
                "minus": self.minus,
            }
        else:
            return {
                "id": self.id,
                "condition_type": self.condition_type,
                "indicator": self.indicator,
                "minus": self.minus,
                "object_field_id": self.object_field_id,
            }
