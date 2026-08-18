# app/services/review_parser.py


def parse_review(package_name: str, review):

    review_id = review.get("reviewId")

    comments = review.get("comments", [])

    user_comment = None

    for comment in comments:

        if "userComment" in comment:
            user_comment = comment["userComment"]
            break

    if not user_comment:
        return None

    return {
        "review_id": review_id,

        "package_name": package_name,

        "author_name": review.get(
            "authorName"
        ),

        "review_text": user_comment.get(
            "text"
        ),

        "star_rating": user_comment.get(
            "starRating"
        ),

        "review_date": user_comment.get(
            "lastModified"
        ),

        "app_version": user_comment.get(
            "appVersionName"
        ),

        "device_info": {
            "device": user_comment.get(
                "device"
            ),
            "device_metadata": user_comment.get(
                "deviceMetadata"
            ),
        },

        "android_version": user_comment.get(
            "androidOsVersion"
        ),

        "device_model": user_comment.get(
            "deviceModel"
        ),

        "device_manufacturer": user_comment.get(
            "deviceManufacturer"
        ),

        "raw_data": review,
    }