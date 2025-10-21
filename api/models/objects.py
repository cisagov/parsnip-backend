from .base import db


class Object(db.Model):
    """Protocol object (message structure) with fields/dependencies/switches.
    """
    __tablename__ = 'objects'
    id = db.Column(db.Integer, primary_key=True)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=True)
    name = db.Column(db.String, nullable=False)
    reference = db.Column(db.String)
    note = db.Column(db.String)
    log_independently = db.Column(db.Boolean, default=False, nullable=False)
    log_with_parent = db.Column(db.Boolean, default=True, nullable=False)
    endianness = db.Column(db.String)
    scope = db.Column(db.String, default='general', nullable=False)
    depends_on = db.relationship('ObjectDependency', backref='object', cascade="all, delete-orphan", lazy=True)
    fields = db.relationship('ObjectField', backref='object', cascade="all, delete-orphan", lazy=True)
    switches = db.relationship('Switch', backref='object', cascade="all, delete-orphan", lazy=True)
    
    __table_args__ = (
        db.UniqueConstraint('configuration_id', 'name', name='_config_object_name_uc'),
    )

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "Reference": self.reference,
                "Notes": self.note,
                "LogIndependently": self.log_independently,
                "LogWithParent": self.log_with_parent,
                "Endianness": self.endianness,
                "Scope": self.scope,
                "DependsOn": [dep.as_dict(custom_keys=True) for dep in self.depends_on],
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
                "scope": self.scope,
                "depends_on": [dep.as_dict() for dep in self.depends_on],
                "fields": [field.as_dict() for field in self.fields]
            }


class ObjectDependency(db.Model):
    """A named dependency input required to parse an Object."""
    __tablename__ = 'object_dependencies'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id'), nullable=False)
    name = db.Column(db.String, nullable=False)
    type = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    notes = db.Column(db.String)
    endianness = db.Column(db.String)
    size = db.Column(db.Integer)
    reference_type = db.Column(db.String)
    reference_scope = db.Column(db.String)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Name": self.name,
                "Type": self.type,
                "Description": self.description,
                "Notes": self.notes,
                "Endianness": self.endianness,
                "Size": self.size,
                "ReferenceType": self.reference_type,
                "ReferenceScope": self.reference_scope
            }
        else:
            return {
                "id": self.id,
                "object_id": self.object_id,
                "name": self.name,
                "type": self.type,
                "description": self.description,
                "notes": self.notes,
                "endianness": self.endianness,
                "size": self.size,
                "reference_type": self.reference_type,
                "reference_scope": self.reference_scope
            }


class ObjectField(db.Model):
    """Field within an Object (byte-offset based with optional references)."""
    __tablename__ = 'object_fields'
    id = db.Column(db.Integer, primary_key=True)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False)
    offset = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String)
    type = db.Column(db.String, nullable=False)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    inputs = db.Column(db.JSON)
    additional_inputs = db.Column(db.JSON)
    conditional_fields = db.Column(db.JSON)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Offset": self.offset,
                "Name": self.name,
                "Description": self.description,
                "Type": self.type,
                "Size": self.size,
                "Notes": self.notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "Inputs": self.inputs,
                "AdditionalInputs": self.additional_inputs,
                "ConditionalFields": self.conditional_fields,
                "UntilCondition": self.until_condition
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
                "inputs": self.inputs,
                "additional_inputs": self.additional_inputs,
                "conditional_fields": self.conditional_fields,
                "until_condition": self.until_condition
            }
