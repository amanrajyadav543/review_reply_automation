# app/jobs/scheduler.py

from apscheduler.schedulers.blocking import BlockingScheduler

from app.workers.review_fetcher import fetch_and_queue_reviews

scheduler = BlockingScheduler()


scheduler.add_job(
    fetch_and_queue_reviews,
    "interval",
    minutes=1,

    id="playstore-review-fetcher",
    max_instances=1,
    coalesce=True,
)


if __name__ == "__main__":

    print(
        "Review scheduler started..."
    )

    scheduler.start()