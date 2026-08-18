
from app.db.database import Base
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    DateTime,
)
from sqlalchemy.sql import func

from app.db.database import Base


class ReviewReply(Base):
    __tablename__ = "review_replies"

    id = Column(Integer, primary_key=True)

    review_id = Column(
        String,
        nullable=False,
        index=True
    )

    generated_reply = Column(Text, nullable=False)

    model_name = Column(String, nullable=True)

    model_version = Column(String, nullable=True)

    status = Column(
        String,
        default="GENERATED"
    )

    # Human approval
    approved_by = Column(String, nullable=True)

    approved_at = Column(DateTime, nullable=True)

    rejected_at = Column(DateTime, nullable=True)

    rejection_reason = Column(Text, nullable=True)

    # Google Play response
    google_response = Column(Text, nullable=True)

    posted_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )