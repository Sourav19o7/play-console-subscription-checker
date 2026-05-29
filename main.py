import os
import json
import argparse
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/androidpublisher"]


def get_service():
    credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
    credentials = service_account.Credentials.from_service_account_file(
        credentials_path, scopes=SCOPES
    )
    return build("androidpublisher", "v3", credentials=credentials)


def list_subscriptions(package_name: str):
    service = get_service()
    subscriptions = []
    page_token = None

    print(f"\nFetching subscriptions for: {package_name}\n")

    while True:
        request = service.monetization().subscriptions().list(
            packageName=package_name,
            pageToken=page_token,
        )
        response = request.execute()
        subscriptions.extend(response.get("subscriptions", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break

    if not subscriptions:
        print("No subscriptions found.")
        return

    for sub in subscriptions:
        product_id = sub.get("productId", "N/A")
        listings = sub.get("listings", [{}])
        title = listings[0].get("title", "No title") if listings else "No title"

        print(f"  Product ID : {product_id}")
        print(f"  Title      : {title}")

        base_plans = sub.get("basePlans", [])
        if not base_plans:
            print("  Base Plans : None")
        else:
            for bp in base_plans:
                bp_id = bp.get("basePlanId", "N/A")
                state = bp.get("state", "N/A")
                billing = bp.get("autoRenewingBasePlanType", {})
                period = billing.get("billingPeriodDuration", "N/A")
                print(f"  Base Plan  : {bp_id} | State: {state} | Billing Period: {period}")

        print("-" * 50)


def main():
    parser = argparse.ArgumentParser(description="List Google Play subscriptions")
    parser.add_argument(
        "--package",
        required=True,
        help="App package name (e.g. com.viraldevelopment.calai)",
    )
    args = parser.parse_args()
    list_subscriptions(args.package)


if __name__ == "__main__":
    main()
