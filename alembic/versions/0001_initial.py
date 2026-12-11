from alembic import op
import sqlalchemy as sa
revision = '0001'
down_revision = None
def upgrade():
    op.create_table('users', sa.Column('id', sa.Integer, primary_key=True), sa.Column('username', sa.String(64), nullable=False, unique=True), sa.Column('password_hash', sa.Text, nullable=False))
    op.create_table('tasks', sa.Column('id', sa.Integer, primary_key=True), sa.Column('owner_id', sa.Integer, sa.ForeignKey('users.id'), nullable=False), sa.Column('title', sa.String(200), nullable=False), sa.Column('completed', sa.Boolean, nullable=False))
    op.create_index('ix_tasks_owner_id','tasks',['owner_id'])
def downgrade():
    op.drop_table('tasks'); op.drop_table('users')
