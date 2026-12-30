# Import required libraries

import requests
import time
import json
import boto3
from datetime import datetime, timezone


# Step 1 - Define a reusable trade extraction function

def fetch_trade_data(reporter_code, partner_code, period, cmd_code, flow_code):

    url = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"

    params = {
        "reporterCode": reporter_code,
        "partnerCode": partner_code,
        "period": period,
        "cmdCode": cmd_code,
        "flowCode": flow_code
    }

    # Retry mechanism with exponential backoff

    max_attempts = 4

    for attempt in range(max_attempts):

        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 429 and attempt < max_attempts - 1:

            wait_time = 10 * (2 ** attempt)

            print(f"Rate limit reached. Retrying in {wait_time} seconds.")

            time.sleep(wait_time)

            continue

        response.raise_for_status()

        return response.json()


# Step 2 - Validate the API response structure

def validate_trade_data(data):

    if not isinstance(data, dict):
        raise ValueError("Expected a dictionary")

    if data.get("error"):
        raise ValueError(f"API error: {data['error']}")

    if "data" not in data:
        raise ValueError("Missing data field")

    if not isinstance(data["data"], list):
        raise ValueError("Expected a list of records")

    if not data["data"]:
        print("Warning: No trade records returned")

    return data["data"]


# Step 3 - Save the raw API response as a JSON file

def save_trade_data(data, cmd_code, period, partner_code):

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")

    filename = f"trade_data_{cmd_code}_{period}_{partner_code}_{timestamp}.json"

    with open(filename, "w", encoding="utf-8") as f:

        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"Data saved to: {filename}")

    return filename


# Step 4 - Upload the JSON file to Amazon S3

def upload_to_s3(filename):

    s3 = boto3.client("s3", region_name="eu-central-1")

    bucket_name = "global-trade-lakehouse"

    object_key = f"raw/trade_data/{filename}"

    s3.upload_file(filename, bucket_name, object_key)

    print(f"Uploaded successfully: {object_key}")


# Step 5 - Define the product categories

products = {
    "850760": "Lithium-ion batteries",
    "850440": "Static converters",
    "854143": "Solar panels"
}


# Step 6 - Define historical periods

years = ["2022", "2023", "2024", "2025", "2026"]


# Step 7 - Define potential sourcing markets

partners = {
    "0": "World",
    "156": "China",
    "704": "Vietnam",
    "458": "Malaysia",
    "764": "Thailand",
    "356": "India",
    "792": "Türkiye"
}


# Step 8 - Execute historical trade data extraction

def main():

    for year in years:

        for code, name in products.items():

            for partner_code, partner_name in partners.items():

                # Extract data from UN Comtrade

                data = fetch_trade_data(
                    reporter_code="276",
                    partner_code=partner_code,
                    period=year,
                    cmd_code=code,
                    flow_code="M"
                )

                # Validate the API response

                records = validate_trade_data(data)

                print(f"Year: {year}")
                print(f"Product: {name}")
                print(f"HS Code: {code}")
                print(f"Partner: {partner_name}")
                print(f"Partner Code: {partner_code}")
                print(f"Records: {len(records)}")

                # Save the raw API response

                filename = save_trade_data(
                    data,
                    code,
                    year,
                    partner_code
                )

                # Upload the file to S3

                upload_to_s3(filename)

                print("-" * 50)

                # Delay requests to reduce rate limiting

                time.sleep(10)


# Step 9 - Entry point

if __name__ == "__main__":
    main()