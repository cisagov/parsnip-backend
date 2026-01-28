from .base import db

class configToCopyright:
    __tablename__ = 'configToCopyright'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    copyright_id = db.Column(db.Integer, db.ForeignKey('copyright.id', ondelete='CASCADE'), nullable=False)

class configToUserType:
    __tablename__ = 'configToUserType'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    copyright_id = db.Column(db.Integer, db.ForeignKey('usertypes.id', ondelete='CASCADE'), nullable=False)

class configToPortTuple:
    __tablename__ = 'configToPortTuple'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    port_id = db.Column(db.Integer, db.ForeignKey('ports.id', ondelete='CASCADE'), nullable=False)

class configToScope:
    __tablename__ = 'configToScope'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    scope_id = db.Column(db.Integer, db.ForeignKey('scope.id', ondelete='CASCADE'), nullable=False)

class configToBitfields:
    __tablename__ = 'configToBitfields'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    bitfield_id = db.Column(db.Integer, db.ForeignKey('bitfields.id', ondelete='CASCADE'), nullable=False)

class configToEnums:
    __tablename__ = 'configToEnums'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    enum_id = db.Column(db.Integer, db.ForeignKey('enums.id', ondelete='CASCADE'), nullable=False)

class configToObjects:
    __tablename__ = 'configToObjects'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False)

class configToSwitches:
    __tablename__ = 'configToSwitches'
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id', ondelete='CASCADE'), nullable=False)
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id', ondelete='CASCADE'), nullable=False)

class bitfieldToBitfieldFields:
    __tablename__ = 'bitfieldToBitfieldFields'
    bitfield_id = db.Column(db.Integer, db.ForeignKey('bitfields.id', ondelete='CASCADE'), nullable=False)
    bitfield_field_id= db.Column(db.Integer, db.ForeignKey('bitfield_fields.id', ondelete='CASCADE'), nullable=False)

class enumToEnumValues:
    __tablename__ = 'enumToEnumValues'
    enum_id = db.Column(db.Integer, db.ForeignKey('enums.id', ondelete='CASCADE'), nullable=False)
    enum_value_id = db.Column(db.Integer, db.ForeignKey('enum_values.id', ondelete='CASCADE'), nullable=False)

class objectToObjectFields:
    __tablename__ = 'objectToObjectFields'
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False)
    object_field_id = db.Column(db.Integer, db.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=False)

class switchToSwitchOption:
    __tablename__ = 'switchesToSwitchOption'
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id', ondelete='CASCADE'), nullable=False)
    switch_option_id = db.Column(db.Integer, db.ForeignKey('switch_options.id', ondelete='CASCADE'), nullable=False)

class switchToDependencies:
    __tablename__ = 'switchesToDependencies'
    switch_id = db.Column(db.Integer, db.ForeignKey('switches.id', ondelete='CASCADE'), nullable=False)
    dependency_id = db.Column(db.Integer, db.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False)

class objectToDependencies:
    __tablename__ = 'objectToDependencies'
    object_id = db.Column(db.Integer, db.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False)
    dependency_id = db.Column(db.Integer, db.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False)

class conditionalFieldToConditionalTuple:
    __tablename__ = 'conditionalFieldToConditionalTuple'
    conditional_field_id = db.Column(db.Integer, db.ForeignKey('conditional_field.id', ondelete='CASCADE'), nullable=False)
    conditional_tuple_id = db.Column(db.Integer, db.ForeignKey('conditional_tuple.id', ondelete='CASCADE'), nullable=False)

class objecFieldToInput:
    __tablename__ = 'objecFieldToInput'
    object_field_id = db.Column(db.Integer, db.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=False)
    input_id = db.Column(db.Integer, db.ForeignKey('input.id', ondelete='CASCADE'), nullable=False)