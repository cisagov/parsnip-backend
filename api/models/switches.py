from .base import db


class Switch(db.Model):
    """Conditional dispatch associated with a parser."""
    __tablename__ = 'switches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    parser_id = db.Column(db.Integer, db.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True)
    scope_id = db.Column(db.Integer, db.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False)
    parser = db.relationship('Parser', back_populates='switches')
    options = db.relationship('SwitchOption', backref='switch', lazy=True)
    dependencies = db.relationship(
        'Dependency',
        secondary='switch_dependency_associations',
        back_populates='switches',
        lazy=True,
        passive_deletes=True,
    )

    def as_dict(self, include_id=True):
        data = {
            "name": self.name,
            "scope_id": self.scope_id,
            "switch_options": [opt.id for opt in self.options],
        }
        if include_id:
            data["switch_id"] = self.id
        return data


class SwitchAction(db.Model):
    """Action executed when a switch option matches."""
    __tablename__ = 'switch_actions'
    id = db.Column(db.Integer, primary_key=True)
    action_name = db.Column(db.String, nullable=False)
    action_type = db.Column(db.String, nullable=False)
    reference_type = db.Column(db.String, nullable=False)
    scope = db.Column(db.String, nullable=False)

    def as_dict(self, include_id=True):
        data = {
            "action_name": self.action_name,
            "action_type": self.action_type,
            "reference_type": self.reference_type,
            "scope": self.scope,
        }
        if include_id:
            data["action_id"] = self.id
        return data


class SwitchOption(db.Model):
    """Selectable option for a switch, pointing at an action."""
    __tablename__ = 'switch_options'
    id = db.Column(db.Integer, primary_key=True)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id', ondelete='SET NULL'), nullable=True)
    value = db.Column(db.String, nullable=False)
    action_id = db.Column(db.Integer, db.ForeignKey('switch_actions.id', ondelete='SET NULL'), nullable=True)
    action = db.relationship('SwitchAction', backref='options', lazy=True)

    def as_dict(self, include_id=True):
        data = {
            "value": self.value,
            "action": self.action_id,
        }
        if include_id:
            data["option_id"] = self.id
            data["switch_id"] = self.switch_id
        return data
