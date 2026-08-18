

from pydantic import BaseModel

from app.db.database import Base
class GeneratedReviewResponse(BaseModel):

    reply: str

    category: str

    sentiment: str

    confidence: float

    model: str