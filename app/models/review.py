from app.db.database import Base
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Boolean,
    DateTime,
    JSON,
)
from sqlalchemy.sql import func

from app.db.database import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)

    review_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    package_name = Column(String, nullable=False)

    author_name = Column(String, nullable=True)

    review_text = Column(Text, nullable=True)

    star_rating = Column(Integer, nullable=True)

    review_date = Column(DateTime, nullable=True)

    # Device information
    device_info = Column(JSON, nullable=True)

    # App information
    app_version = Column(String, nullable=True)

    android_version = Column(String, nullable=True)

    device_model = Column(String, nullable=True)

    device_manufacturer = Column(String, nullable=True)

    # Processing
    status = Column(
        String,
        default="RECEIVED",
        nullable=False
    )

    # RAW Google response
    raw_data = Column(JSON, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )