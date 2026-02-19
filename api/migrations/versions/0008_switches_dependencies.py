"""refactor switches, actions, options, dependencies

Revision ID: 0008_switches_dependencies
Revises: 0007_conditionals
Create Date: 2026-02-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0008_switches_dependencies'
down_revision = '0007_conditionals'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table('switch_default_actions')
    op.drop_table('switch_options')
    op.drop_table('dependencies')
    op.drop_table('switches')

    op.create_table(
        'switches',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
    )

    op.create_table(
        'switch_actions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('action_name', sa.String(), nullable=False),
        sa.Column('action_type', sa.String(), nullable=False),
        sa.Column('reference_type', sa.String(), nullable=False),
        sa.Column('scope', sa.String(), nullable=False),
    )

    op.create_table(
        'switch_options',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id', ondelete='SET NULL'), nullable=True),
        sa.Column('value', sa.String(), nullable=False),
        sa.Column('action_id', sa.Integer(), sa.ForeignKey('switch_actions.id', ondelete='SET NULL'), nullable=True),
    )

    op.create_table(
        'dependencies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id', ondelete='SET NULL'), nullable=True),
        sa.Column('object_id', sa.Integer(), sa.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('type', sa.String(), nullable=True),
        sa.Column('size', sa.Integer(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('scope', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('notes', sa.String(), nullable=True),
        sa.Column('endianness', sa.String(), nullable=True),
    )


def downgrade():
    op.drop_table('dependencies')
    op.drop_table('switch_options')
    op.drop_table('switch_actions')
    op.drop_table('switches')

    op.create_table(
        'switches',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('object_id', sa.Integer(), sa.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True),
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True),
        sa.Column('until_condition', sa.JSON(), nullable=True),
    )

    op.create_table(
        'switch_default_actions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id'), nullable=False, unique=True),
        sa.Column('type', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('size', sa.Integer(), nullable=True),
        sa.Column('notes', sa.String(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('element_type', sa.String(), nullable=True),
        sa.Column('reference_scope', sa.String(), nullable=True),
        sa.Column('until_condition', sa.JSON(), nullable=True),
    )

    op.create_table(
        'switch_options',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id'), nullable=False),
        sa.Column('value', sa.String(), nullable=False),
        sa.Column('action_name', sa.String(), nullable=False),
        sa.Column('action_description', sa.String(), nullable=True),
        sa.Column('action_type', sa.String(), nullable=False),
        sa.Column('action_size', sa.Integer(), nullable=True),
        sa.Column('action_notes', sa.String(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('element_type', sa.String(), nullable=True),
        sa.Column('reference_scope', sa.String(), nullable=True),
        sa.Column('until_condition', sa.JSON(), nullable=True),
    )

    op.create_table(
        'dependencies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('switch_id', sa.Integer(), sa.ForeignKey('switches.id'), nullable=True),
        sa.Column('object_id', sa.Integer(), sa.ForeignKey('objects.id', ondelete='CASCADE'), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('type', sa.String(), nullable=False),
        sa.Column('size', sa.Integer(), nullable=True),
        sa.Column('reference_type', sa.String(), nullable=True),
        sa.Column('reference_scope', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('notes', sa.String(), nullable=True),
        sa.Column('endianness', sa.String(), nullable=True),
    )
