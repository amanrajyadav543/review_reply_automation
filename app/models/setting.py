
from sqlalchemy import Column, String, Boolean, Integer

from app.db.database import Base


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True)

    hitl_enabled = Column(
        Boolean,
        default=False
    )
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