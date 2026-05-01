"""Store enum values as integers

Revision ID: 0004_enum_values_integer
Revises: 0003_nullable_ref_type
Create Date: 2026-04-29 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '0004_enum_values_integer'
down_revision = '0003_nullable_ref_type'
branch_labels = None
depends_on = None


def _invalid_enum_value_rows(connection):
    return connection.execute(sa.text("""
        SELECT id, field_name, field_value
        FROM enum_values
        WHERE field_value IS NOT NULL
          AND (
            btrim(field_value) !~ '^[0-9]+$'
            OR CASE
              WHEN btrim(field_value) ~ '^[0-9]+$'
              THEN btrim(field_value)::numeric > 18446744073709551615
              ELSE false
            END
          )
        ORDER BY id
        LIMIT 10
    """)).fetchall()


def upgrade():
    connection = op.get_bind()
    invalid_rows = _invalid_enum_value_rows(connection)
    if invalid_rows:
        samples = ", ".join(
            f"id={row.id} name={row.field_name!r} value={row.field_value!r}"
            for row in invalid_rows
        )
        raise RuntimeError(
            "Cannot migrate enum_values.field_value to integer; all existing "
            "non-null values must be unsigned integer strings no larger than "
            f"18446744073709551615. Invalid rows: {samples}"
        )

    op.alter_column(
        'enum_values',
        'field_value',
        existing_type=sa.String(),
        type_=sa.Numeric(precision=20, scale=0),
        existing_nullable=True,
        postgresql_using='btrim(field_value)::numeric(20, 0)',
    )
    op.create_check_constraint(
        'ck_enum_values_field_value_unsigned64',
        'enum_values',
        'field_value IS NULL OR (field_value >= 0 AND field_value <= 18446744073709551615)',
    )


def downgrade():
    op.drop_constraint(
        'ck_enum_values_field_value_unsigned64',
        'enum_values',
        type_='check',
    )
    op.alter_column(
        'enum_values',
        'field_value',
        existing_type=sa.Numeric(precision=20, scale=0),
        type_=sa.String(),
        existing_nullable=True,
        postgresql_using='field_value::text',
    )
