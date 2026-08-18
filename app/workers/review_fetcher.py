# app/jobs/review_fetcher.py


from sqlalchemy.orm import Session

from app.api.google_play.reviews import get_reviews
from app.services.review_parser import parse_review
from app.core.rabbitmq import publish_review
from app.db.database import SessionLocal
from app.models.review import Review


PACKAGE_NAME = "com.cricketLineX.CricketLineX"


def fetch_and_queue_reviews():

    db: Session = SessionLocal()

    try:
        print("\n========================================")
        print("FETCHING GOOGLE PLAY REVIEWS")
        print("========================================")

        response = get_reviews(
            PACKAGE_NAME
        )

        reviews = response.get(
            "reviews",
            []
        )
        print(f"Google Play returned: {len(reviews)} reviews")

        for review in reviews:

            parsed = parse_review(
                PACKAGE_NAME,
                review
            )

            if not parsed:
                continue

            review_id = parsed["review_id"]

            # Check PostgreSQL
            existing = (
                db.query(Review)
                .filter(
                    Review.review_id == review_id
                )
                .first()
            )

            if existing:
                print(
                    f"Skipping existing review: {review_id}"
                )
                continue

            print(f"🆕 New review: {review_id}")

            # Save first
            db_review = Review(
                review_id=review_id,
                package_name=parsed["package_name"],
                author_name=parsed["author_name"],
                review_text=parsed["review_text"],
                star_rating=parsed["star_rating"],
                app_version=parsed["app_version"],
                android_version=parsed["android_version"],
                device_model=parsed["device_model"],
                device_manufacturer=parsed[
                    "device_manufacturer"
                ],
                device_info=parsed["device_info"],
                raw_data=parsed["raw_data"],
                status="QUEUED",
            )

            db.add(db_review)

            db.commit()
            print(f"✅ Saved review to PostgreSQL: {review_id}")

            # Send RabbitMQ message
            publish_review({
                "review_id": review_id,
                "package_name": PACKAGE_NAME,
            })
            print(f"🐰 Published review to RabbitMQ: {review_id}")

            print(
                f"Queued review: {review_id}"
            )

    finally:

        db.close()