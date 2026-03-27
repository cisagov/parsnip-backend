"""clean baseline schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-03-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = '0001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'configurations',
        sa.Column('configuration_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('entry_point', sa.String(), nullable=False),
        sa.Column('uses_tcp', sa.Boolean(), nullable=False),
        sa.Column('uses_layer_2', sa.Boolean(), nullable=False),
        sa.Column('ethernet_protocol_number', sa.Integer(), nullable=True),
        sa.Column('version', sa.String(), nullable=True),
        sa.Column('short_description', sa.String(), nullable=True),
        sa.Column('long_description', sa.String(), nullable=True),
        sa.Column('uses_udp', sa.Boolean(), nullable=False),
        sa.Column('conversion_file', sa.String(), nullable=True),
        sa.Column('signature_file', sa.String(), nullable=True),
        sa.Column('gitignore', sa.String(), nullable=True),
        sa.Column('scope', postgresql.ARRAY(sa.String()), nullable=True),
    )

    op.create_table(
        'user_types',
        sa.Column('user_type_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('type_name', sa.String(), nullable=False),
        sa.Column('function_name', sa.String(), nullable=True),
        sa.Column('return_type', sa.String(), nullable=True),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id'), nullable=True),
    )

    op.create_table(
        'port_tuples',
        sa.Column('port_tuple_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('tcp_or_udp', sa.String(), nullable=False),
        sa.Column('number', sa.Integer(), nullable=False),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id'), nullable=True),
    )

    op.create_table(
        'scopes',
        sa.Column('scope_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id'), nullable=True),
    )

    op.create_table(
        'copyright',
        sa.Column('copyright_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('copyright_holder_name', sa.String(), nullable=False),
        sa.Column('copyright_contact_email', sa.String(), nullable=False),
        sa.Column('license', sa.String(), nullable=False),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id'), nullable=True),
    )

    op.create_table(
        'parsers',
        sa.Column('parser_id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('parser_name', sa.String(), unique=True, nullable=False),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id'), nullable=True),
    )

    op.create_table(
        'enums',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
        sa.Column('scope_id', sa.Integer(), sa.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('reference', sa.String(), nullable=True),
        sa.Column('note', sa.String(), nullable=True),
        sa.Column('size', sa.Integer(), nullable=False),
        sa.Column('endianness', sa.String(), nullable=True),
        sa.UniqueConstraint('parser_id', 'name', name='_parser_enum_name_uc'),
    )

    op.create_table(
        'enum_values',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('field_name', sa.String(), nullable=False),
        sa.Column('field_value', sa.String(), nullable=True),
        sa.Column('log_value', sa.String(), nullable=True),
        sa.Column('field_note', sa.String(), nullable=True),
    )

    op.create_table(
        'enum_value_associations',
        sa.Column('enum_id', sa.Integer(), sa.ForeignKey('enums.id', ondelete='CASCADE'), nullable=False),
        sa.Column('enum_value_id', sa.Integer(), sa.ForeignKey('enum_values.id', ondelete='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('enum_id', 'enum_value_id'),
        sa.UniqueConstraint('enum_value_id'),
    )

    op.create_table(
        'bitfields',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
        sa.Column('scope_id', sa.Integer(), sa.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('bitfield_name', sa.String(), nullable=False),
        sa.Column('bitfield_reference', sa.String(), nullable=True),
        sa.Column('bitfield_note', sa.String(), nullable=True),
        sa.Column('bitfield_size', sa.Integer(), nullable=False),
        sa.Column('endianness', sa.String(), nullable=True),
    )

    op.create_table(
        'bitfield_fields',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('field_name', sa.String(), nullable=False),
        sa.Column('field_description', sa.String(), nullable=True),
        sa.Column('field_note', sa.String(), nullable=True),
        sa.Column('field_type', sa.String(), nullable=False),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('bit_range', sa.String(), nullable=True),
        sa.Column('starting_bit', sa.Integer(), nullable=False),
        sa.Column('ending_bit', sa.Integer(), nullable=True),
    )

    op.create_table(
        'bitfield_field_associations',
        sa.Column('bitfield_id', sa.Integer(), sa.ForeignKey('bitfields.id', ondelete='CASCADE'), nullable=False),
        sa.Column('bitfield_field_id', sa.Integer(), sa.ForeignKey('bitfield_fields.id', ondelete='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('bitfield_id', 'bitfield_field_id'),
        sa.UniqueConstraint('bitfield_field_id'),
    )

    op.create_table(
        'objects',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('reference', sa.String(), nullable=True),
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
        sa.Column('scope_id', sa.Integer(), sa.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('note', sa.String(), nullable=True),
        sa.Column('log_independently', sa.Boolean(), nullable=False),
        sa.Column('log_with_parent', sa.Boolean(), nullable=False),
        sa.Column('endianness', sa.String(), nullable=True),
        sa.UniqueConstraint('parser_id', 'name', name='_parser_object_name_uc'),
    )

    op.create_table(
        'object_fields',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('object_id', sa.Integer(), sa.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True),
        sa.Column('offset', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('type', sa.String(), nullable=False),
        sa.Column('size', sa.Integer(), nullable=True),
        sa.Column('notes', sa.String(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('element_type', sa.String(), nullable=True),
        sa.Column('reference_scope', sa.String(), nullable=True),
        sa.Column('endianness', sa.String(), nullable=True),
        sa.Column('inputs', sa.JSON(), nullable=True),
        sa.Column('additional_inputs', sa.JSON(), nullable=True),
        sa.Column('until_condition', sa.JSON(), nullable=True),
    )

    op.create_table(
        'conditional_fields',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('conditional_type', sa.String(), nullable=True),
        sa.Column('conditional_and', sa.Boolean(), nullable=True),
        sa.Column('conditional_or', sa.Boolean(), nullable=True),
        sa.Column('object_field_id', sa.Integer(), sa.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=True),
    )

    op.create_table(
        'conditional_tuples',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('indicator', sa.String(), nullable=True),
        sa.Column('operator', sa.String(), nullable=True),
        sa.Column('value', sa.Integer(), nullable=True),
        sa.Column('conditional_field_id', sa.Integer(), sa.ForeignKey('conditional_fields.id', ondelete='CASCADE'), nullable=True),
    )

    op.create_table(
        'until_conditionals',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('condition_type', sa.String(), nullable=True),
        sa.Column('indicator', sa.String(), nullable=True),
        sa.Column('minus', sa.Integer(), nullable=True),
        sa.Column('object_field_id', sa.Integer(), sa.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=True),
    )

    op.create_table(
        'switches',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
        sa.Column('scope_id', sa.Integer(), sa.ForeignKey('scopes.scope_id', ondelete='RESTRICT'), nullable=False),
    )

    op.create_table(
        'switch_actions',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('action_name', sa.String(), nullable=False),
        sa.Column('action_type', sa.String(), nullable=False),
        sa.Column('reference_type', sa.String(), nullable=False),
        sa.Column('scope', sa.String(), nullable=False),
    )

    op.create_table(
        'switch_options',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id', ondelete='SET NULL'), nullable=True),
        sa.Column('value', sa.String(), nullable=False),
        sa.Column('action_id', sa.Integer(), sa.ForeignKey('switch_actions.id', ondelete='SET NULL'), nullable=True),
    )

    op.create_table(
        'dependencies',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('type', sa.String(), nullable=True),
        sa.Column('size', sa.Integer(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('scope', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('notes', sa.String(), nullable=True),
        sa.Column('endianness', sa.String(), nullable=True),
    )

    op.create_table(
        'switch_dependency_associations',
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id', ondelete='CASCADE'), nullable=False),
        sa.Column('dependency_id', sa.Integer(), sa.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('switch_id', 'dependency_id'),
        sa.UniqueConstraint('dependency_id'),
    )

    op.create_table(
        'object_dependency_associations',
        sa.Column('object_id', sa.Integer(), sa.ForeignKey('objects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('dependency_id', sa.Integer(), sa.ForeignKey('dependencies.id', ondelete='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('object_id', 'dependency_id'),
        sa.UniqueConstraint('dependency_id'),
    )

    op.create_table(
        'input',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('source', sa.String(), nullable=False),
        sa.Column('is_additional', sa.Boolean(), nullable=False),
        sa.Column('object_field_id', sa.Integer(), sa.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=True),
    )


def downgrade():
    op.drop_table('input')
    op.drop_table('object_dependency_associations')
    op.drop_table('switch_dependency_associations')
    op.drop_table('dependencies')
    op.drop_table('switch_options')
    op.drop_table('switch_actions')
    op.drop_table('switches')
    op.drop_table('until_conditionals')
    op.drop_table('conditional_tuples')
    op.drop_table('conditional_fields')
    op.drop_table('object_fields')
    op.drop_table('objects')
    op.drop_table('bitfield_field_associations')
    op.drop_table('bitfield_fields')
    op.drop_table('bitfields')
    op.drop_table('enum_value_associations')
    op.drop_table('enum_values')
    op.drop_table('enums')
    op.drop_table('parsers')
    op.drop_table('copyright')
    op.drop_table('scopes')
    op.drop_table('port_tuples')
    op.drop_table('user_types')
    op.drop_table('configurations')
