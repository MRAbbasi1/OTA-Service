"""Explicit, bounded removal of operational history."""

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import AuditEvent, DeviceCommunication, UpdateAttempt
from app.domain.errors import DomainError
from app.services.audit import AuditService

PURGE_BATCH_SIZE = 5000


class RetentionSource(StrEnum):
    AUDIT_EVENTS = "audit-events"
    DEVICE_COMMUNICATIONS = "device-communications"
    UPDATE_ATTEMPTS = "update-attempts"


def purge_history(
    session: Session,
    *,
    actor: str,
    source: RetentionSource,
    before: datetime,
    device_id: int | None,
    release_id: int | None,
) -> int:
    if before >= datetime.now(UTC):
        raise DomainError("retention_cutoff_invalid")

    if release_id is not None and source is not RetentionSource.UPDATE_ATTEMPTS:
        raise DomainError("retention_scope_invalid")

    model: type[AuditEvent] | type[DeviceCommunication] | type[UpdateAttempt]
    if source is RetentionSource.AUDIT_EVENTS:
        if device_id is not None:
            raise DomainError("retention_scope_invalid")
        ids = select(AuditEvent.id).where(AuditEvent.created_at < before)
        model = AuditEvent
    elif source is RetentionSource.DEVICE_COMMUNICATIONS:
        model = DeviceCommunication
        ids = select(DeviceCommunication.id).where(DeviceCommunication.completed_at < before)
        if device_id is not None:
            ids = ids.where(DeviceCommunication.device_id == device_id)
    else:
        model = UpdateAttempt
        ids = select(UpdateAttempt.id).where(UpdateAttempt.created_at < before)
        if device_id is not None:
            ids = ids.where(UpdateAttempt.device_id == device_id)
        if release_id is not None:
            ids = ids.where(UpdateAttempt.release_id == release_id)

    batch = ids.order_by(model.id).limit(PURGE_BATCH_SIZE).with_for_update(skip_locked=True)
    deleted = len(
        session.scalars(delete(model).where(model.id.in_(batch)).returning(model.id)).all()
    )
    AuditService(session).record(
        actor,
        "history_purged",
        source.value,
        device_id,
        {"cutoff_at": before.isoformat(), "deleted_count": deleted, "release_id": release_id},
    )
    session.commit()
    return deleted
