from flask import Blueprint, jsonify, request

from models import db, Bitfield, BitfieldField, Parser, bitfield_field_associations
from scope_utils import resolve_scope_id
from serializers import bitfield_docx_dict, bitfield_field_docx_dict, impacted_parsers_for_parser_id
from validators import validate_bitfield_data, validate_bitfield_field_data

bitfields_bp = Blueprint('bitfields', __name__)


BITFIELD_REQUIRED_FIELDS = [
    'bitfield_name',
    'bitfield_size',
    'bitfield_endianness',
    'bitfield_note',
    'bitfield_reference',
]
BITFIELD_FIELD_REQUIRED_FIELDS = [
    'field_name',
    'field_description',
    'field_note',
    'field_type',
    'reference_type',
    'starting_bit',
    'ending_bit',
]


def _get_parser(parser_id: int):
    parser = Parser.query.get(parser_id)
    if not parser:
        return None, (jsonify({"error": "Parser not found"}), 404)
    return parser, None


def _normalize_bitfield_payload(data: dict) -> dict:
    return data


def _normalize_bitfield_field_payload(data: dict) -> dict:
    mapping = {
        "bitfield_field_name": "field_name",
        "bitfield_field_description": "field_description",
        "bitfield_field_note": "field_note",
        "bitfield_field_type": "field_type",
        "bitfield_field_reference_type": "reference_type",
        "bitfield_field_starting_bit": "starting_bit",
        "bitfield_field_ending_bit": "ending_bit",
    }
    for src, dest in mapping.items():
        if src in data and dest not in data:
            data[dest] = data.get(src)
    return data


def _bitfield_field_entry(field):
    return {
        "id": field.id,
        "name": field.field_name,
        "starting_bit": field.starting_bit,
        "ending_bit": field.ending_bit,
    }


def _bitfield_field_payload_entry(data: dict, field_id=None) -> dict:
    return {
        "id": field_id,
        "name": data.get("field_name"),
        "starting_bit": data.get("starting_bit"),
        "ending_bit": data.get("ending_bit", data.get("starting_bit")),
    }


def _bitfield_field_label(entry: dict) -> str:
    name = entry.get("name") or "unnamed"
    field_id = entry.get("id")
    if field_id is None:
        return name
    return f"{name} (id {field_id})"


def _format_bit_range(start: int, end: int) -> str:
    if start == end:
        return str(start)
    return f"{start}-{end}"


def _validate_bitfield_field_entries(bitfield_name: str, bitfield_size: int, entries: list[dict]):
    max_bit = bitfield_size - 1
    intervals = []

    for entry in entries:
        start = entry.get("starting_bit")
        end = entry.get("ending_bit", start)
        if start is None or end is None:
            return jsonify({
                "error": (
                    f"Bitfield field '{_bitfield_field_label(entry)}' must define "
                    "starting_bit and ending_bit"
                )
            }), 400
        if start < 0 or end < 0:
            return jsonify({
                "error": (
                    f"Bitfield field '{_bitfield_field_label(entry)}' uses "
                    f"negative bit range {_format_bit_range(start, end)}"
                )
            }), 400
        if start > end:
            return jsonify({
                "error": (
                    f"Bitfield field '{_bitfield_field_label(entry)}' has "
                    f"starting_bit {start} greater than ending_bit {end}"
                )
            }), 400
        if end > max_bit:
            return jsonify({
                "error": (
                    f"Bitfield field '{_bitfield_field_label(entry)}' uses bits "
                    f"{_format_bit_range(start, end)}, which is out of range for "
                    f"bitfield '{bitfield_name}' with size {bitfield_size}; "
                    f"valid bit indexes are 0 through {max_bit}"
                )
            }), 400
        intervals.append((start, end, entry))

    intervals.sort(key=lambda item: (item[0], item[1], item[2].get("id") or 0))
    for index in range(1, len(intervals)):
        previous_start, previous_end, previous = intervals[index - 1]
        start, end, current = intervals[index]
        if start <= previous_end:
            overlap_start = max(previous_start, start)
            overlap_end = min(previous_end, end)
            return jsonify({
                "error": (
                    f"Bitfield '{bitfield_name}' has overlapping fields: "
                    f"'{_bitfield_field_label(previous)}' and "
                    f"'{_bitfield_field_label(current)}' both use bit range "
                    f"{_format_bit_range(overlap_start, overlap_end)}"
                )
            }), 400

    return None


def _validate_bitfield_fields(bitfield: Bitfield, fields, *, extra_entries=None, exclude_field_id=None, size=None, name=None):
    entries = [
        _bitfield_field_entry(field)
        for field in fields
        if exclude_field_id is None or field.id != exclude_field_id
    ]
    if extra_entries:
        entries.extend(extra_entries)
    return _validate_bitfield_field_entries(
        name or bitfield.bitfield_name,
        size or bitfield.bitfield_size,
        entries,
    )


def _load_bitfield_fields(field_ids):
    if field_ids is None:
        return None, None
    if not isinstance(field_ids, list):
        return None, (jsonify({"error": "bitfield_field_ids must be a list"}), 400)
    if len(field_ids) != len(set(field_ids)):
        return None, (jsonify({"error": "bitfield_field_ids must contain unique entries"}), 400)

    fields = BitfieldField.query.filter(BitfieldField.id.in_(field_ids)).all() if field_ids else []
    if len(fields) != len(field_ids):
        return None, (jsonify({"error": "One or more bitfield_field_ids not found"}), 404)

    return fields, None


def _apply_bitfield_fields(bitfield: Bitfield, field_ids):
    if field_ids is None:
        return None
    fields, load_error = _load_bitfield_fields(field_ids)
    if load_error:
        return load_error

    field_error = _validate_bitfield_fields(bitfield, fields)
    if field_error:
        return field_error

    association_delete = bitfield_field_associations.delete().where(
        bitfield_field_associations.c.bitfield_id == bitfield.id
    )
    db.session.execute(association_delete)

    if field_ids:
        db.session.execute(
            bitfield_field_associations.delete().where(
                bitfield_field_associations.c.bitfield_field_id.in_(field_ids)
            )
        )
        db.session.execute(
            bitfield_field_associations.insert(),
            [
                {"bitfield_id": bitfield.id, "bitfield_field_id": field.id}
                for field in fields
            ],
        )

    return None


def _associate_field_with_bitfield(bitfield: Bitfield, field: BitfieldField):
    field_error = _validate_bitfield_fields(
        bitfield,
        bitfield.fields,
        extra_entries=[_bitfield_field_entry(field)],
        exclude_field_id=field.id,
    )
    if field_error:
        return field_error

    db.session.execute(
        bitfield_field_associations.delete().where(
            bitfield_field_associations.c.bitfield_field_id == field.id
        )
    )
    db.session.execute(
        bitfield_field_associations.insert(),
        [{"bitfield_id": bitfield.id, "bitfield_field_id": field.id}],
    )
    return None


def _bitfield_ids_for_field(field_id: int):
    rows = (
        db.session.query(bitfield_field_associations.c.bitfield_id)
        .filter(bitfield_field_associations.c.bitfield_field_id == field_id)
        .all()
    )
    return [row[0] for row in rows]


def _compute_bit_range(starting_bit, ending_bit):
    if starting_bit == ending_bit:
        return str(starting_bit)
    return f"{starting_bit}-{ending_bit}"


@bitfields_bp.route('/parsers/<int:parser_id>/bitfields', methods=['GET'])
def get_bitfields_for_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    bitfields = Bitfield.query.filter_by(parser_id=parser.id).all()

    return jsonify({
        "num_bitfields": len(bitfields),
        "bitfields": [bitfield_docx_dict(bf) for bf in bitfields],
    }), 200


@bitfields_bp.route('/parsers/<int:parser_id>/bitfields', methods=['POST'])
def add_bitfield_to_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(
        data,
        required_fields=BITFIELD_REQUIRED_FIELDS,
    )
    if error_response:
        return jsonify(error_response), status

    scope_id, scope_error = resolve_scope_id(data.get('scope_id'), parser=parser)
    if scope_error:
        return scope_error

    bitfield = Bitfield(
        parser_id=parser.id,
        scope_id=scope_id,
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('bitfield_endianness'),
    )
    db.session.add(bitfield)
    db.session.flush()

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_field_ids'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"bitfield_id": bitfield.id}), 201


@bitfields_bp.route('/parsers/<int:parser_id>/bitfields', methods=['PUT'])
def associate_bitfield_with_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    bitfield_id = data.get("bitfield_id")
    if bitfield_id is None:
        return jsonify({"error": "bitfield_id is required"}), 400

    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    bitfield.parser_id = parser.id
    db.session.commit()
    return '', 204


@bitfields_bp.route('/parsers/<int:parser_id>/bitfields', methods=['DELETE'])
def disassociate_bitfield_from_parser(parser_id: int):
    parser, error = _get_parser(parser_id)
    if error:
        return error

    data = request.get_json() or {}
    bitfield_id = data.get("bitfield_id")
    if bitfield_id is None:
        return jsonify({"error": "bitfield_id is required"}), 400

    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    if bitfield.parser_id != parser.id:
        return jsonify({"error": "Bitfield does not belong to this parser"}), 404

    bitfield.parser_id = None
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields', methods=['GET'])
def get_bitfields():
    bitfields = Bitfield.query.all()
    return jsonify({
        "num_bitfields": len(bitfields),
        "bitfields": [bitfield_docx_dict(bf) for bf in bitfields],
    }), 200


@bitfields_bp.route('/bitfields', methods=['POST'])
def add_bitfield():
    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(data, required_fields=BITFIELD_REQUIRED_FIELDS)
    if error_response:
        return jsonify(error_response), status

    scope_id, scope_error = resolve_scope_id(data.get('scope_id'))
    if scope_error:
        return scope_error

    bitfield = Bitfield(
        scope_id=scope_id,
        bitfield_name=data['bitfield_name'],
        bitfield_reference=data.get('bitfield_reference'),
        bitfield_note=data.get('bitfield_note'),
        bitfield_size=data['bitfield_size'],
        endianness=data.get('bitfield_endianness'),
    )
    db.session.add(bitfield)
    db.session.flush()

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_field_ids'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return jsonify({"bitfield_id": bitfield.id}), 201


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['GET'])
def get_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify(bitfield_docx_dict(bitfield, include_id=True)), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['PUT'])
def update_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = _normalize_bitfield_payload(request.get_json() or {})
    error_response, status = validate_bitfield_data(data, required_fields=BITFIELD_REQUIRED_FIELDS)
    if error_response:
        return jsonify(error_response), status

    scope_id, scope_error = resolve_scope_id(data.get('scope_id', bitfield.scope_id), parser=bitfield.parser)
    if scope_error:
        return scope_error

    if "bitfield_field_ids" in data:
        prospective_fields, load_error = _load_bitfield_fields(data.get('bitfield_field_ids') or [])
        if load_error:
            return load_error
    else:
        prospective_fields = bitfield.fields

    field_error = _validate_bitfield_fields(
        bitfield,
        prospective_fields,
        size=data['bitfield_size'],
        name=data['bitfield_name'],
    )
    if field_error:
        return field_error

    bitfield.bitfield_name = data['bitfield_name']
    bitfield.bitfield_reference = data.get('bitfield_reference')
    bitfield.bitfield_note = data.get('bitfield_note')
    bitfield.bitfield_size = data['bitfield_size']
    bitfield.endianness = data.get('bitfield_endianness')
    bitfield.scope_id = scope_id

    apply_error = _apply_bitfield_fields(bitfield, data.get('bitfield_field_ids'))
    if apply_error:
        db.session.rollback()
        return apply_error

    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields/<int:bitfield_id>', methods=['DELETE'])
def delete_bitfield(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    impacted = impacted_parsers_for_parser_id(bitfield.parser_id)
    db.session.delete(bitfield)
    db.session.commit()
    return jsonify({"impacted_parser_names": impacted}), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['GET'])
def get_bitfield_fields(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404
    return jsonify({
        "num_bitfield_fields": len(bitfield.fields),
        "bitfield_fields": [bitfield_field_docx_dict(field) for field in bitfield.fields],
    }), 200


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['POST'])
def add_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(
        data,
        required_fields=BITFIELD_FIELD_REQUIRED_FIELDS,
    )
    if error_response:
        return jsonify(error_response), status

    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)
    field_error = _validate_bitfield_fields(
        bitfield,
        bitfield.fields,
        extra_entries=[_bitfield_field_payload_entry(data)],
    )
    if field_error:
        return field_error

    field = BitfieldField(
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=_compute_bit_range(starting_bit, ending_bit),
    )
    db.session.add(field)
    db.session.flush()
    error = _associate_field_with_bitfield(bitfield, field)
    if error:
        db.session.rollback()
        return error
    db.session.commit()
    return jsonify({"bitfield_field_id": field.id}), 201


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['PUT'])
def associate_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("bitfield_field_id")
    if field_id is None:
        return jsonify({"error": "bitfield_field_id is required"}), 400

    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    error = _associate_field_with_bitfield(bitfield, field)
    if error:
        return error
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfields/<int:bitfield_id>/bitfield_fields', methods=['DELETE'])
def disassociate_bitfield_field(bitfield_id):
    bitfield = Bitfield.query.get(bitfield_id)
    if not bitfield:
        return jsonify({"error": "Bitfield not found"}), 404

    data = request.get_json() or {}
    field_id = data.get("bitfield_field_id")
    if field_id is None:
        return jsonify({"error": "bitfield_field_id is required"}), 400

    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    association = (
        db.session.query(bitfield_field_associations.c.bitfield_field_id)
        .filter(bitfield_field_associations.c.bitfield_id == bitfield_id)
        .filter(bitfield_field_associations.c.bitfield_field_id == field_id)
        .first()
    )
    if not association:
        return jsonify({"error": "Bitfield field not associated with bitfield"}), 404

    db.session.execute(
        bitfield_field_associations.delete()
        .where(bitfield_field_associations.c.bitfield_id == bitfield_id)
        .where(bitfield_field_associations.c.bitfield_field_id == field_id)
    )
    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfield_fields', methods=['GET'])
def list_bitfield_fields():
    fields = BitfieldField.query.all()
    return jsonify({
        "num_bitfield_fields": len(fields),
        "bitfield_fields": [bitfield_field_docx_dict(field) for field in fields],
    }), 200


@bitfields_bp.route('/bitfield_fields', methods=['POST'])
def create_bitfield_field():
    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(
        data,
        required_fields=BITFIELD_FIELD_REQUIRED_FIELDS,
    )
    if error_response:
        return jsonify(error_response), status

    starting_bit = data.get('starting_bit', 0)
    ending_bit = data.get('ending_bit', starting_bit)

    field = BitfieldField(
        field_name=data['field_name'],
        field_description=data.get('field_description'),
        field_note=data.get('field_note'),
        field_type=data['field_type'],
        reference_type=data.get('reference_type'),
        starting_bit=starting_bit,
        ending_bit=ending_bit,
        bit_range=_compute_bit_range(starting_bit, ending_bit),
    )
    db.session.add(field)
    db.session.commit()
    return jsonify({"bitfield_field_id": field.id}), 201


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['GET'])
def get_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404
    return jsonify(bitfield_field_docx_dict(field, include_id=True)), 200


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['PUT'])
def update_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    data = _normalize_bitfield_field_payload(request.get_json() or {})
    error_response, status = validate_bitfield_field_data(
        data,
        required_fields=BITFIELD_FIELD_REQUIRED_FIELDS,
    )
    if error_response:
        return jsonify(error_response), status

    starting_bit = data.get('starting_bit', field.starting_bit)
    ending_bit = data.get('ending_bit', field.ending_bit)

    for bitfield_id in _bitfield_ids_for_field(field.id):
        bitfield = Bitfield.query.get(bitfield_id)
        if bitfield is None:
            continue
        field_error = _validate_bitfield_fields(
            bitfield,
            bitfield.fields,
            extra_entries=[
                _bitfield_field_payload_entry(
                    {
                        **data,
                        "starting_bit": starting_bit,
                        "ending_bit": ending_bit,
                    },
                    field_id=field.id,
                )
            ],
            exclude_field_id=field.id,
        )
        if field_error:
            return field_error

    field.field_name = data['field_name']
    field.field_description = data.get('field_description')
    field.field_note = data.get('field_note')
    field.field_type = data['field_type']
    field.reference_type = data.get('reference_type')
    field.starting_bit = starting_bit
    field.ending_bit = ending_bit
    field.bit_range = _compute_bit_range(starting_bit, ending_bit)

    db.session.commit()
    return '', 204


@bitfields_bp.route('/bitfield_fields/<int:field_id>', methods=['DELETE'])
def delete_bitfield_field(field_id):
    field = BitfieldField.query.get(field_id)
    if not field:
        return jsonify({"error": "Bitfield field not found"}), 404

    impacted = _bitfield_ids_for_field(field.id)

    db.session.delete(field)
    db.session.commit()
    return jsonify({"impacted_bitfield_ids": impacted}), 200
