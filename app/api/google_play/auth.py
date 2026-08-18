from pathlib import Path

from google.oauth2 import service_account
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

BASE_DIR = Path(__file__).resolve().parents[3]

SERVICE_ACCOUNT_FILE = (
    BASE_DIR / "credentials" / "service-account.json"
)
print("Credentials path:", SERVICE_ACCOUNT_FILE)
print("Credentials exists:", SERVICE_ACCOUNT_FILE.exists())

SCOPES = [
    "https://www.googleapis.com/auth/androidpublisher"
]


def get_credentials():

    credentials = (
        service_account
        .Credentials
        .from_service_account_file(
            str(SERVICE_ACCOUNT_FILE),
            scopes=SCOPES,
        )
    )

    credentials.refresh(Request())

    return credentials
def get_play_service():

    credentials = get_credentials()

    service = build(
        "androidpublisher",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )

    return service