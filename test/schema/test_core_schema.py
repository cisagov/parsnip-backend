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


def _get_column_data_type(cursor, table_name, column_name):
    cursor.execute(
        """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = %s
          AND column_name = %s
        """,
        (table_name, column_name),
    )
    row = cursor.fetchone()
    assert row is not None, f"Missing column {table_name}.{column_name}"
    return row[0]


def _get_numeric_precision_scale(cursor, table_name, column_name):
    cursor.execute(
        """
        SELECT numeric_precision, numeric_scale
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = %s
          AND column_name = %s
        """,
        (table_name, column_name),
    )
    row = cursor.fetchone()
    assert row is not None, f"Missing column {table_name}.{column_name}"
    return row


def _get_check_constraints(cursor, table_name):
    cursor.execute(
        """
        SELECT constraint_name
        FROM information_schema.table_constraints
        WHERE table_schema = 'public'
          AND table_name = %s
          AND constraint_type = 'CHECK'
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
            "scope_id",
        },
        "enum_values": {
            "id",
            "field_name",
            "field_value",
            "log_value",
            "field_note",
        },
        "enum_value_associations": {
            "enum_id",
            "enum_value_id",
        },
        "bitfields": {
            "id",
            "parser_id",
            "bitfield_name",
            "bitfield_reference",
            "bitfield_note",
            "bitfield_size",
            "endianness",
            "scope_id",
        },
        "bitfield_fields": {
            "id",
            "field_name",
            "field_description",
            "field_note",
            "field_type",
            "reference_type",
            "bit_range",
            "starting_bit",
            "ending_bit",
        },
        "bitfield_field_associations": {
            "bitfield_id",
            "bitfield_field_id",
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
            "scope_id",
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
            "scope_id",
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
            "name",
            "type",
            "size",
            "reference_type",
            "scope",
            "description",
            "notes",
            "endianness",
        },
        "switch_dependency_associations": {
            "switch_id",
            "dependency_id",
        },
        "object_dependency_associations": {
            "object_id",
            "dependency_id",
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

            bitfield_field_columns = _get_columns(cursor, "bitfield_fields")
            assert "bitfield_id" not in bitfield_field_columns
            assert "field_scope" not in bitfield_field_columns

            enum_value_columns = _get_columns(cursor, "enum_values")
            assert "enum_id" not in enum_value_columns
            assert _get_column_data_type(cursor, "enum_values", "field_value") == "numeric"
            assert _get_numeric_precision_scale(cursor, "enum_values", "field_value") == (20, 0)
            assert (
                "ck_enum_values_field_value_unsigned64"
                in _get_check_constraints(cursor, "enum_values")
            )

            dependency_columns = _get_columns(cursor, "dependencies")
            assert "switch_id" not in dependency_columns
            assert "object_id" not in dependency_columns
