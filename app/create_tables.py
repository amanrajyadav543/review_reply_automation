from app.db.database import Base, engine

from app.models.review import Review
from app.models.review_reply import ReviewReply
from app.models.setting import SystemSetting


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Done!")