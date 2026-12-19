"""Administrative cleanup endpoints for retained history."""

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime, BaseModel, ConfigDict, PositiveInt
from sqlalchemy.orm import Session

from app.api.v1.deps import get_session
from app.api.v1.errors import raise_domain_error
from app.api.v1.security import LogsPurge
from app.domain.errors import DomainError
from app.services.retention import PURGE_BATCH_SIZE, RetentionSource, purge_history

router = APIRouter(prefix="/api/v1/admin/retention", tags=["retention"])


class RetentionPurgeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    before: AwareDatetime
    device_id: PositiveInt | None = None
    release_id: PositiveInt | None = None


class RetentionPurgeResult(BaseModel):
    deleted: int
    batch_size: int


@router.post("/{source}/purge")
def purge_logs(
    source: RetentionSource,
    payload: RetentionPurgeRequest,
    admin: LogsPurge,
    session: Session = Depends(get_session),
) -> RetentionPurgeResult:
    try:
        deleted = purge_history(
            session,
            actor=admin.email,
            source=source,
            before=payload.before,
            device_id=payload.device_id,
            release_id=payload.release_id,
        )
    except DomainError as exc:
        session.rollback()
        raise_domain_error(exc)
    return RetentionPurgeResult(deleted=deleted, batch_size=PURGE_BATCH_SIZE)
