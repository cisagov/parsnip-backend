import os
import psycopg2


def _db_dsn():
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "mydb")
    user = os.getenv("DB_USER", "user")
    password = os.getenv("DB_PASSWORD", "password")
    return f"dbname={name} user={user} password={password} host={host} port={port}"


def _get_columns(cursor, table_name):
    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
        """,
        (table_name,),
    )
    return {row[0] for row in cursor.fetchall()}


def test_core_schema_tables_and_columns():
    expected = {
        "parsers": {
            "parser_id",
            "parser_name",
            "configuration_id",
        },
        "configurations": {
            "configuration_id",
            "entry_point",
            "uses_tcp",
            "uses_udp",
            "uses_layer_2",
            "ethernet_protocol_number",
            "version",
            "short_description",
            "long_description",
            "conversion_file",
            "signature_file",
            "gitignore",
        },
        "port_tuples": {
            "port_tuple_id",
            "number",
            "tcp_or_udp",
            "configuration_id",
        },
        "scopes": {
            "scope_id",
            "name",
            "configuration_id",
        },
        "user_types": {
            "user_type_id",
            "type_name",
            "function_name",
            "return_type",
            "configuration_id",
        },
        "copyright": {
            "copyright_id",
            "copyright_holder_name",
            "copyright_contact_email",
            "license",
            "configuration_id",
        },
        "enums": {
            "id",
            "parser_id",
            "name",
            "reference",
            "note",
            "size",
            "endianness",
        },
        "enum_values": {
            "id",
            "enum_id",
            "field_name",
            "field_value",
            "log_value",
            "field_note",
        },
        "bitfields": {
            "id",
            "parser_id",
            "bitfield_name",
            "bitfield_reference",
            "bitfield_note",
            "bitfield_size",
            "endianness",
        },
        "bitfield_fields": {
            "id",
            "bitfield_id",
            "field_name",
            "field_description",
            "field_note",
            "field_type",
            "reference_type",
            "field_scope",
            "bit_range",
            "starting_bit",
            "ending_bit",
        },
        "objects": {
            "id",
            "parser_id",
            "name",
            "reference",
            "note",
            "log_independently",
            "log_with_parent",
            "endianness",
            "scope",
        },
        "object_fields": {
            "id",
            "object_id",
            "offset",
            "name",
            "description",
            "type",
            "size",
            "notes",
            "reference_type",
            "element_type",
            "reference_scope",
            "endianness",
            "inputs",
            "additional_inputs",
            "until_condition",
        },
        "conditional_fields": {
            "id",
            "conditional_type",
            "conditional_and",
            "conditional_or",
            "object_field_id",
        },
        "conditional_tuples": {
            "id",
            "indicator",
            "operator",
            "value",
            "conditional_field_id",
        },
        "until_conditionals": {
            "id",
            "condition_type",
            "indicator",
            "minus",
            "object_field_id",
        },
        "switches": {
            "id",
            "name",
            "parser_id",
        },
        "switch_actions": {
            "id",
            "action_name",
            "action_type",
            "reference_type",
            "scope",
        },
        "switch_options": {
            "id",
            "switch_id",
            "value",
            "action_id",
        },
        "dependencies": {
            "id",
            "switch_id",
            "object_id",
            "name",
            "type",
            "size",
            "reference_type",
            "scope",
            "description",
            "notes",
            "endianness",
        },
    }

    with psycopg2.connect(_db_dsn()) as conn:
        with conn.cursor() as cursor:
            for table_name, expected_columns in expected.items():
                actual_columns = _get_columns(cursor, table_name)
                missing = expected_columns - actual_columns
                assert not missing, (
                    f"Missing columns in {table_name}: {sorted(missing)}"
                )
