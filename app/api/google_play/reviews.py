from googleapiclient.discovery import build

from app.api.google_play.auth import get_credentials

def get_play_service():

    credentials = get_credentials()

    return build(
        "androidpublisher",
        "v3",
        credentials=credentials
    )
def get_reviews(package_name: str):
    service = get_play_service()

    response = (
        service
        .reviews()
        .list(
            packageName=package_name,
            maxResults=100
        )
        .execute()
    )

    return response