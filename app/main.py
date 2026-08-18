from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.google_play.reviews import get_reviews
from app.api.google_play.reply import reply_to_review

from app.db.database import get_db

from app.models.setting import SystemSetting
from app.models.review import Review
from app.models.review_reply import ReviewReply


app = FastAPI(
    title="Review Automation API",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Review Automation API is running"
    }

@app.get("/reviews")
def reviews():

    package_name = "com.cricketLineX.CricketLineX"

    result = get_reviews(package_name)

    return {
        "package_name": package_name,
        "review_count": len(result.get("reviews", [])),
        "reviews": result.get("reviews", [])
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

class HITLRequest(BaseModel):

    enabled: bool


@app.put("/admin/settings/hitl")
def update_hitl(
    request: HITLRequest,
    db: Session = Depends(get_db)
):

    setting = (
        db.query(SystemSetting)
        .first()
    )

    if not setting:

        setting = SystemSetting(
            hitl_enabled=request.enabled
        )

        db.add(setting)

    else:

        setting.hitl_enabled = (
            request.enabled
        )

    db.commit()

    return {
        "hitl_enabled": request.enabled
    }

@app.get("/admin/settings/hitl")
def get_hitl(db: Session = Depends(get_db)):

    setting = db.query(
        SystemSetting
    ).first()

    return {
        "hitl_enabled": (
            setting.hitl_enabled
            if setting
            else False
        )
    }
@app.get("/admin/reviews/pending")
def pending_reviews(
    db: Session = Depends(get_db)
):

    replies = (
        db.query(ReviewReply)
        .filter(
            ReviewReply.status ==
            "WAITING_APPROVAL"
        )
        .all()
    )

    return replies

@app.post("/admin/reviews/{review_id}/approve")
def approve_review(
    review_id: str,
    db: Session = Depends(get_db)
):

    review = (
        db.query(Review)
        .filter(
            Review.review_id == review_id
        )
        .first()
    )

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    reply = (
        db.query(ReviewReply)
        .filter(
            ReviewReply.review_id == review_id,
            ReviewReply.status == "WAITING_APPROVAL"
        )
        .first()
    )

    if not reply:
        raise HTTPException(
            status_code=404,
            detail="Pending reply not found"
        )

    # DEBUG
    print("=" * 60)
    print("APPROVING REVIEW")
    print("Review ID:", review.review_id)
    print("Author:", review.author_name)
    print("Rating:", review.star_rating)
    print("DATABASE REPLY:")
    print(reply.generated_reply)
    print("=" * 60)

    google_response = reply_to_review(
        package_name=review.package_name,
        review_id=review.review_id,
        reply_text=reply.generated_reply,
    )

    print("=" * 60)
    print("GOOGLE PLAY RESPONSE:")
    print(google_response)
    print("=" * 60)

    reply.status = "POSTED"

    reply.google_response = str(
        google_response
    )

    reply.posted_at = datetime.utcnow()

    review.status = "POSTED"

    db.commit()

    return {
        "status": "posted",
        "review_id": review_id,
        "reply": reply.generated_reply,
        "google_response": google_response
    }
class RejectRequest(BaseModel):

    reason: str | None = None


@app.post(
    "/admin/reviews/{review_id}/reject"
)
def reject_review(
    review_id: str,
    request: RejectRequest,
    db: Session = Depends(get_db)
):

    reply = (
        db.query(ReviewReply)
        .filter(
            ReviewReply.review_id ==
            review_id,

            ReviewReply.status ==
            "WAITING_APPROVAL"
        )
        .first()
    )

    if not reply:

        raise HTTPException(
            status_code=404,
            detail="Reply not found"
        )

    reply.status = "REJECTED"

    reply.rejected_at = datetime.utcnow()

    reply.rejection_reason = (
        request.reason
    )

    db.commit()

    return {
        "status": "rejected"
    }
@app.get("/admin/reviews/pending")
def pending_reviews(
    db: Session = Depends(get_db)
):

    replies = (
        db.query(ReviewReply)
        .filter(
            ReviewReply.status ==
            "WAITING_APPROVAL"
        )
        .all()
    )

    return replies

@app.post(
    "/admin/reviews/{review_id}/approve"
)
def approve_review(
    review_id: str,
    db: Session = Depends(get_db)
):

    review = (
        db.query(Review)
        .filter(
            Review.review_id == review_id
        )
        .first()
    )

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    reply = (
        db.query(ReviewReply)
        .filter(
            ReviewReply.review_id == review_id,
            ReviewReply.status == "WAITING_APPROVAL"
        )
        .first()
    )

    if not reply:
        raise HTTPException(
            status_code=404,
            detail="Pending reply not found"
        )

    print(
        f"🚀 Posting approved reply: {review_id}"
    )

    google_response = reply_to_review(
        package_name=review.package_name,
        review_id=review.review_id,
        reply_text=reply.generated_reply,
    )

    reply.status = "POSTED"

    reply.google_response = str(
        google_response
    )

    reply.posted_at = datetime.utcnow()

    review.status = "POSTED"

    db.commit()

    return {
        "status": "posted",
        "review_id": review_id,
        "reply": reply.generated_reply,
        "google_response": google_response
    }