"""Database-level double booking protection (EXCLUDE constraint, btree_gist).

Revision ID: 0002
Revises: 0001
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        """
        ALTER TABLE bookings ADD CONSTRAINT ex_bookings_no_overlap
        EXCLUDE USING gist (
            room_id WITH =,
            daterange(check_in, check_out, '[)') WITH &&
        ) WHERE (status IN ('pending', 'confirmed', 'checked_in'))
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS ix_hotels_rating ON hotels (rating DESC)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_rooms_price ON rooms (price_per_night)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_rooms_price")
    op.execute("DROP INDEX IF EXISTS ix_hotels_rating")
    op.execute("ALTER TABLE bookings DROP CONSTRAINT IF EXISTS ex_bookings_no_overlap")
