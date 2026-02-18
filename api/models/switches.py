from .base import db


class Switch(db.Model):
    """Conditional dispatch attached to an Object with dependencies and options."""
    __tablename__ = 'switches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True)
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True)
    default_action = db.relationship('SwitchDefaultAction', backref='switch', uselist=False, cascade="all, delete-orphan", lazy=True)
    until_condition = db.Column(db.JSON)
    dependencies = db.relationship('Dependency', backref='switch', cascade="all, delete-orphan", lazy=True)
    options = db.relationship('SwitchOption', backref='switch', cascade="all, delete-orphan", lazy=True)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "name": self.name,
                "default_action": self.default_action.as_dict(custom_keys=True) if self.default_action else None,
                "until_condition": self.until_condition,
                "dependencies": [dep.as_dict(custom_keys=True) for dep in self.dependencies],
                "options": [opt.as_dict(custom_keys=True) for opt in self.options]
            }
        else:
            return {
                "id": self.id,
                "name": self.name,
                "object_id": self.object_id,
                "configuration_id": self.configuration_id,
                "default_action": self.default_action.as_dict() if self.default_action else None,
                "until_condition": self.until_condition,
                "dependencies": [dep.as_dict() for dep in self.dependencies],
                "options": [opt.as_dict() for opt in self.options]
            }

class SwitchOption(db.Model):
    """A case option: value and the action to take (object/enum/etc.)."""
    __tablename__ = 'switch_options'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False)
    value = db.Column(db.String, nullable=False)
    action_name = db.Column(db.String, nullable=False)
    action_description = db.Column(db.String)
    action_type = db.Column(db.String, nullable=False)
    action_size = db.Column(db.Integer)
    action_notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Value": self.value,
                "ActionName": self.action_name,
                "ActionDescription": self.action_description,
                "ActionType": self.action_type,
                "ActionSize": self.action_size,
                "ActionNotes": self.action_notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "UntilCondition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "switch_id": self.switch_id,
                "value": self.value,
                "action_name": self.action_name,
                "action_description": self.action_description,
                "action_type": self.action_type,
                "action_size": self.action_size,
                "action_notes": self.action_notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "until_condition": self.until_condition
            }


class SwitchDefaultAction(db.Model):
    """Fallback action when no switch option matches."""
    __tablename__ = 'switch_default_actions'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id'), nullable=False, unique=True)
    type = db.Column(db.String)
    name = db.Column(db.String)
    description = db.Column(db.String)
    size = db.Column(db.Integer)
    notes = db.Column(db.String)
    reference_type = db.Column(db.String)
    element_type = db.Column(db.String)
    reference_scope = db.Column(db.String)
    until_condition = db.Column(db.JSON)

    def as_dict(self, custom_keys=False):
        if custom_keys:
            return {
                "Type": self.type,
                "Name": self.name,
                "Description": self.description,
                "Size": self.size,
                "Notes": self.notes,
                "ReferenceType": self.reference_type,
                "ElementType": self.element_type,
                "ReferenceScope": self.reference_scope,
                "UntilCondition": self.until_condition
            }
        else:
            return {
                "id": self.id,
                "switch_id": self.switch_id,
                "type": self.type,
                "name": self.name,
                "description": self.description,
                "size": self.size,
                "notes": self.notes,
                "reference_type": self.reference_type,
                "element_type": self.element_type,
                "reference_scope": self.reference_scope,
                "until_condition": self.until_condition
            }
