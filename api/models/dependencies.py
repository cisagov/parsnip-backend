from .base import db


object_dependency_associations = db.Table(
    'object_dependency_associations',
    db.Column('object_id', db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False),
    db.Column('dependency_id', db.Integer, db.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False, unique=True),
    db.PrimaryKeyConstraint('object_id', 'dependency_id'),
)


switch_dependency_associations = db.Table(
    'switch_dependency_associations',
    db.Column('switch_id', db.Integer, db.ForeignKey('switches.id', ondelete='CASCADE'), nullable=False),
    db.Column('dependency_id', db.Integer, db.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False, unique=True),
    db.PrimaryKeyConstraint('switch_id', 'dependency_id'),
)


class Dependency(db.Model):
    """
    Can apply to both switches and objects.
    For switches, this is the "switch-on" field.
    For objects, these are any values that need to be passed to the object
    """
    __tablename__ = 'dependencies'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=True)
    type = db.Column(db.String, nullable=True)
    size = db.Column(db.Integer)
    reference_type = db.Column(db.String)
    scope = db.Column(db.String)
    description = db.Column(db.String)
    notes = db.Column(db.String)
    endianness = db.Column(db.String)
    reference_scope = db.synonym('scope')
    objects = db.relationship(
        'Object',
        secondary=object_dependency_associations,
        back_populates='depends_on',
        lazy=True,
        passive_deletes=True,
    )
    switches = db.relationship(
        'Switch',
        secondary=switch_dependency_associations,
        back_populates='dependencies',
        lazy=True,
        passive_deletes=True,
    )

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.name,
                "type": self.type,
                "size": self.size,
                "reference_type": self.reference_type,
                "scope": self.scope,
                "description": self.description,
                "notes": self.notes,
                "endianness": self.endianness
            }
        else:
            return {
                "id": self.id,
                "switch_ids": [switch.id for switch in self.switches],
                "object_ids": [obj.id for obj in self.objects],
                "name": self.name,
                "type": self.type,
                "size": self.size,
                "reference_type": self.reference_type,
                "scope": self.scope,
                "description": self.description,
                "notes": self.notes,
                "endianness": self.endianness
            }


class Input(db.Model):
    """The opposite of a dependency. This is the value that fills the dependency."""
    __tablename__ = "input"
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String, nullable=False)
    is_additional = db.Column(db.Boolean, nullable=False)
    minus = db.Column(db.Integer, nullable=True)
    object_field_id = db.Column(db.Integer, db.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=True)
    switch_action_id = db.Column(db.Integer, db.ForeignKey('switch_actions.id', ondelete='CASCADE'), nullable=True)
    object_field = db.relationship('ObjectField', backref='input_items', lazy=True)
    switch_action = db.relationship('SwitchAction', backref='input_items', lazy=True)

    def as_dict(self, custom_keys=False):
        return {
            "id": self.id,
            "source": self.source,
            "is_additional": self.is_additional,
            "minus": self.minus,
            "object_field_id": self.object_field_id,
            "switch_action_id": self.switch_action_id,
        }
