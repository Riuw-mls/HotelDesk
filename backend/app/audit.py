"""Security / business audit logging into the audit_logs table."""

from __future__ import annotations

import logging

from fastapi import Request
from sqlalchemy.orm import Session

from app.models import AuditLog

logger = logging.getLogger("qonaqhub.audit")


def audit(
    db: Session,
    action: str,
    *,
    user_id: int | None = None,
    entity: str = "",
    entity_id: object = "",
    details: dict[str, object] | None = None,
    request: Request | None = None,
) -> None:
    """Add an audit record to the current transaction (caller commits)."""
    ip = request.client.host if request is not None and request.client else ""
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            entity=entity,
            entity_id=str(entity_id),
            details=details or {},
            ip_address=ip,
        )
    )
    logger.info("audit action=%s user=%s entity=%s:%s", action, user_id, entity, entity_id)
