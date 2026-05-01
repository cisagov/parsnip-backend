from typing import Optional

from flask import jsonify

from models import Scope, db


GENERAL_SCOPE_NAME = "general"


def ensure_scope(name: str = GENERAL_SCOPE_NAME, configuration_id: Optional[int] = None) -> Scope:
    scope = Scope.query.filter_by(name=name, configuration_id=configuration_id).first()
    if scope:
        return scope

    scope = Scope(name=name, configuration_id=configuration_id)
    db.session.add(scope)
    db.session.flush()
    return scope


def resolve_scope_id(scope_id: Optional[int], parser=None):
    if scope_id is not None:
        scope = Scope.query.get(scope_id)
        if not scope:
            return None, (jsonify({"error": "Scope not found"}), 404)
        return scope.id, None

    configuration_id = parser.configuration_id if parser is not None else None
    scope = ensure_scope(configuration_id=configuration_id)
    return scope.id, None
