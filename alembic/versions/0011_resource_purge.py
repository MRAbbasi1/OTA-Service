"""Persist firmware purge recovery and reserve deleted publication paths."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0011_resource_purge"
down_revision: str | Sequence[str] | None = "0010_optional_raw_efuse_mac"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("firmware_releases", sa.Column("purge_started_at", sa.DateTime(timezone=True)))
    op.add_column("firmware_releases", sa.Column("upload_id", sa.String(36)))
    op.create_index("ix_update_attempts_release_id", "update_attempts", ["release_id"])
    op.create_table(
        "retired_firmware_versions",
        sa.Column("device_type_code", sa.String(64), primary_key=True),
        sa.Column("platform", sa.String(64), primary_key=True),
        sa.Column("version", sa.String(15), primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("retired_firmware_versions")
    op.drop_index("ix_update_attempts_release_id", table_name="update_attempts")
    op.drop_column("firmware_releases", "upload_id")
    op.drop_column("firmware_releases", "purge_started_at")
