from app.api.google_play.auth import get_play_service


def reply_to_review(
    package_name: str,
    review_id: str,
    reply_text: str,
):
    service = get_play_service()

    response = (
        service
        .reviews()
        .reply(
            packageName=package_name,
            reviewId=review_id,
            body={
                "replyText": reply_text
            }
        )
        .execute()
    )

    return response