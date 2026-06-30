import uuid

from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.user import User


def record_audit(
    db: Session,
    *,
    user: User | None,
    action: str,
    entity_type: str | None = None,
    entity_id: uuid.UUID | None = None,
    diff: dict | None = None,
    ip_address: str | None = None,
    commit: bool = True,
) -> AuditLog:
    """Append an immutable audit-trail entry. Caller controls commit batching."""
    log = AuditLog(
        user_id=user.id if user else None,
        account_type=user.account_type if user else None,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        diff=diff,
        ip_address=ip_address,
    )
    db.add(log)
    if commit:
        db.commit()
    return log
