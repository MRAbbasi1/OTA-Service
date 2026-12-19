from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.db.models import AuditEvent

PATH = "/api/v1/admin/retention/audit-events/purge"


def test_audit_cleanup_is_bounded_by_cutoff_and_writes_a_receipt(
    client: TestClient, engine: Engine
) -> None:
    cutoff = datetime.now(UTC) - timedelta(days=1)
    with Session(engine) as session:
        session.add_all(
            [
                AuditEvent(
                    action="older_event",
                    actor="operator",
                    resource_type="device",
                    created_at=cutoff - timedelta(days=1),
                ),
                AuditEvent(
                    action="later_event",
                    actor="operator",
                    resource_type="device",
                    created_at=cutoff,
                ),
            ]
        )
        session.commit()

    response = client.post(PATH, json={"before": cutoff.isoformat()})
    assert response.status_code == 200
    assert response.json()["deleted"] == 1
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    with Session(engine) as session:
        actions = set(session.scalars(select(AuditEvent.action)))
        assert "older_event" not in actions
        assert {"later_event", "history_purged"} <= actions
        receipt = session.scalars(
            select(AuditEvent).where(AuditEvent.action == "history_purged")
        ).one()
        assert receipt.detail is not None
        assert receipt.detail["deleted_count"] == 1
        assert receipt.detail["cutoff_at"] == cutoff.isoformat()


def test_cleanup_requires_authentication_and_valid_cutoff(
    anonymous_client: TestClient, client: TestClient
) -> None:
    cutoff = datetime.now(UTC) + timedelta(days=1)
    assert anonymous_client.post(PATH, json={"before": cutoff.isoformat()}).status_code == 401
    response = client.post(PATH, json={"before": cutoff.isoformat()})
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "retention_cutoff_invalid"
