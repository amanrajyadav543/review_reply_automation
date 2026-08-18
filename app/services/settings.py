from sqlalchemy.orm import Session

from app.models.setting import SystemSetting


def is_hitl_enabled(db: Session) -> bool:
    setting = (
        db.query(SystemSetting)
        .first()
    )

    if not setting:
        return False

    return setting.hitl_enabled
