from datetime import datetime

from app.db.database import SessionLocal
from app.models.review import Review
from app.models.review_reply import ReviewReply

from app.api.google_play.huggingface import (
    generate_review_reply
)

from app.api.google_play.reply import (
    reply_to_review
)

from app.services.settings import (
    is_hitl_enabled
)


def process_review(message: dict):

    # RabbitMQ sends a dictionary like:
    #
    # {
    #     "review_id": "...",
    #     "package_name": "..."
    # }

    review_id = message["review_id"]

    db = SessionLocal()

    try:

        # =========================
        # FIND REVIEW
        # =========================

        review = (
            db.query(Review)
            .filter(
                Review.review_id == review_id
            )
            .first()
        )

        if not review:

            print(
                f"❌ Review not found: {review_id}"
            )

            return

        print("\n==============================")
        print("PROCESSING REVIEW")
        print("==============================")

        print(
            f"Review ID: {review.review_id}"
        )

        print(
            f"Package: {review.package_name}"
        )

        print(
            f"Review: {review.review_text}"
        )

        print(
            f"Rating: {review.star_rating}"
        )

        # =========================
        # CHECK IF ALREADY PROCESSED
        # =========================

        existing_reply = (
            db.query(ReviewReply)
            .filter(
                ReviewReply.review_id == review.review_id
            )
            .first()
        )

        if existing_reply:

            print(
                f"⏭️ Reply already exists "
                f"for review: {review.review_id}"
            )

            print(
                f"Current status: "
                f"{existing_reply.status}"
            )

            return

        # =========================
        # GENERATE AI REPLY
        # =========================

        print("\n🤖 Generating AI reply...")

        generated_reply = generate_review_reply(
            review_text=review.review_text,
            rating=review.star_rating,
            author_name=review.author_name,
            app_version=review.app_version,
        )

        print("\n🤖 AI RESPONSE:")
        print("--------------------------------")
        print(generated_reply)
        print("--------------------------------")

        # =========================
        # CHECK HITL
        # =========================

        hitl_enabled = is_hitl_enabled(db)

        print(
            f"\nHITL enabled: {hitl_enabled}"
        )

        # =========================
        # CREATE REPLY
        # =========================

        reply = ReviewReply(
            review_id=review.review_id,
            generated_reply=generated_reply,
            created_at=datetime.utcnow(),
        )

        db.add(reply)

        # =========================
        # HITL ON
        # =========================

        if hitl_enabled:

            print("\n⏸️ HITL ON")

            print(
                "Reply requires human approval."
            )

            reply.status = "WAITING_APPROVAL"

            review.status = "WAITING_APPROVAL"

            db.commit()

            print(
                "⏸️ Waiting for human approval..."
            )

        # =========================
        # HITL OFF
        # =========================

        else:

            print("\n🚀 HITL OFF")

            print(
                "Posting reply automatically..."
            )

            google_response = reply_to_review(
                package_name=review.package_name,
                review_id=review.review_id,
                reply_text=generated_reply,
            )

            reply.status = "POSTED"

            reply.google_response = str(
                google_response
            )

            reply.posted_at = datetime.utcnow()

            review.status = "POSTED"

            db.commit()

            print(
                "\n✅ Reply posted successfully!"
            )

    except Exception as e:

        db.rollback()

        print(
            f"\n❌ Review processing failed:"
        )

        print(e)

        raise

    finally:

        db.close()