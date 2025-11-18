"""Initial schema for BESS data

Revision ID: 001
Revises:
Create Date: 2025-01-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create BMU measurements table
    op.create_table(
        'bmu_measurements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('total_current', sa.Float(), nullable=True, comment='Total current (A)'),
        sa.Column('soc', sa.Float(), nullable=True, comment='State of Charge (%)'),
        sa.Column('max_charge_current', sa.Float(), nullable=True, comment='Max charge current (A)'),
        sa.Column('max_disch_current', sa.Float(), nullable=True, comment='Max discharge current (A)'),
        sa.Column('max_cell_volt', sa.Float(), nullable=True, comment='Max cell voltage (V)'),
        sa.Column('min_cell_volt', sa.Float(), nullable=True, comment='Min cell voltage (V)'),
        sa.Column('max_cell_temp', sa.Float(), nullable=True, comment='Max cell temperature (°C)'),
        sa.Column('min_cell_temp', sa.Float(), nullable=True, comment='Min cell temperature (°C)'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_bmu_measurements_id', 'bmu_measurements', ['id'])
    op.create_index('ix_bmu_measurements_timestamp', 'bmu_measurements', ['timestamp'])
    op.create_index('ix_bmu_timestamp_soc', 'bmu_measurements', ['timestamp', 'soc'])
    op.create_index('ix_bmu_soc', 'bmu_measurements', ['soc'])

    # Create SBMU measurements table
    op.create_table(
        'sbmu_measurements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('bmu_measurement_id', sa.Integer(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('sbmu_number', sa.Integer(), nullable=False, comment='SBMU number (1-12)'),
        sa.Column('max_allowed_charge_current', sa.Float(), nullable=True, comment='Max allowed charge current (A)'),
        sa.Column('max_allowed_discharge_current', sa.Float(), nullable=True, comment='Max allowed discharge current (A)'),
        sa.Column('current', sa.Float(), nullable=True, comment='Actual current (A)'),
        sa.ForeignKeyConstraint(['bmu_measurement_id'], ['bmu_measurements.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_sbmu_measurements_id', 'sbmu_measurements', ['id'])
    op.create_index('ix_sbmu_measurements_timestamp', 'sbmu_measurements', ['timestamp'])
    op.create_index('ix_sbmu_timestamp_number', 'sbmu_measurements', ['timestamp', 'sbmu_number'])
    op.create_index('ix_sbmu_bmu_id', 'sbmu_measurements', ['bmu_measurement_id'])

    # Create rack measurements table
    op.create_table(
        'rack_measurements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('soc', sa.Float(), nullable=True, comment='State of Charge (%)'),
        sa.Column('rack_current', sa.Float(), nullable=True, comment='Rack current (A)'),
        sa.Column('rack_max_temp', sa.Float(), nullable=True, comment='Max rack temperature (°C)'),
        sa.Column('rack_min_temp', sa.Float(), nullable=True, comment='Min rack temperature (°C)'),
        sa.Column('rack_avg_cell_volt', sa.Float(), nullable=True, comment='Average cell voltage (V)'),
        sa.Column('rack_max_cell_volt', sa.Float(), nullable=True, comment='Max cell voltage (V)'),
        sa.Column('rack_min_cell_volt', sa.Float(), nullable=True, comment='Min cell voltage (V)'),
        sa.Column('rack_voltage_deviation_mv', sa.Float(), nullable=True, comment='Voltage deviation (mV)'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_rack_measurements_id', 'rack_measurements', ['id'])
    op.create_index('ix_rack_measurements_timestamp', 'rack_measurements', ['timestamp'])
    op.create_index('ix_rack_timestamp_soc', 'rack_measurements', ['timestamp', 'soc'])
    op.create_index('ix_rack_soc_voltage_dev', 'rack_measurements', ['soc', 'rack_voltage_deviation_mv'])
    op.create_index('ix_rack_timestamp', 'rack_measurements', ['timestamp'])


def downgrade() -> None:
    op.drop_index('ix_rack_timestamp', table_name='rack_measurements')
    op.drop_index('ix_rack_soc_voltage_dev', table_name='rack_measurements')
    op.drop_index('ix_rack_timestamp_soc', table_name='rack_measurements')
    op.drop_index('ix_rack_measurements_timestamp', table_name='rack_measurements')
    op.drop_index('ix_rack_measurements_id', table_name='rack_measurements')
    op.drop_table('rack_measurements')

    op.drop_index('ix_sbmu_bmu_id', table_name='sbmu_measurements')
    op.drop_index('ix_sbmu_timestamp_number', table_name='sbmu_measurements')
    op.drop_index('ix_sbmu_measurements_timestamp', table_name='sbmu_measurements')
    op.drop_index('ix_sbmu_measurements_id', table_name='sbmu_measurements')
    op.drop_table('sbmu_measurements')

    op.drop_index('ix_bmu_soc', table_name='bmu_measurements')
    op.drop_index('ix_bmu_timestamp_soc', table_name='bmu_measurements')
    op.drop_index('ix_bmu_measurements_timestamp', table_name='bmu_measurements')
    op.drop_index('ix_bmu_measurements_id', table_name='bmu_measurements')
    op.drop_table('bmu_measurements')
