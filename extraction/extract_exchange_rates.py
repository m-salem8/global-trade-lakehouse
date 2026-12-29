import requests
from datetime import datetime, timezone
import json
import boto3


# Function 1 - Extract data from API
def fetch_exchange_rates():
    url = "https://api.frankfurter.dev/v2/rates"

    params = {
        "base": "EUR",
        "quotes": "USD,CNY,GBP"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    return response.json()


# Function 2 - Save data locally
def save_data(data):
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = f"exchange_rates_{timestamp}.json"

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    return filename


# Function 3 - Upload data to S3
def upload_to_s3(filename):
    s3 = boto3.client("s3", region_name="eu-central-1")

    bucket_name = "global-trade-lakehouse"
    object_key = f"raw/exchange_rates/{filename}"

    s3.upload_file(filename, bucket_name, object_key)

    print(f"Uploaded successfully: {object_key}")


# Main execution
def main():
    data = fetch_exchange_rates()
    filename = save_data(data)
    upload_to_s3(filename)


if __name__ == "__main__":
    main()