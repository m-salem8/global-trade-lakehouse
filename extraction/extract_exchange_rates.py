"""
Exchange Rate Extraction Pipeline

Purpose:
    Extract exchange rates from the Frankfurter API,
    save them locally as a JSON file, and upload the
    file to Amazon S3.

Source: Frankfurter API
Destination: Amazon S3 (Raw/Landing Zone)
Authentication: AWS CLI profile
"""

import requests
from datetime import datetime, timezone
import json
import boto3


# 1. API configuration
# Define the API endpoint and request parameters.

url = "https://api.frankfurter.dev/v2/rates"

params = {
    "base": "EUR",
    "quotes": "USD,CNY,GBP"
}


# 2. Data extraction
# Send an HTTP GET request to retrieve exchange rates.

response = requests.get(url, params=params)

# Stop execution if the API returns an HTTP error.
response.raise_for_status()

# Deserialize the JSON response into a Python object.
data = response.json()


# 3. Generate a unique filename
# Use a UTC timestamp to identify each extraction
# and avoid overwriting previously extracted files.

timestamp = datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

filename = f"exchange_rates_{timestamp}.json"


# 4. Save data locally
# Serialize the Python data into a JSON file.
# The context manager automatically closes the file.

with open(filename, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

print(f"Data saved to {filename}")


# 5. Initialize the S3 client
# Boto3 obtains credentials from the configured
# AWS authentication chain, including AWS_PROFILE.

s3 = boto3.client("s3", region_name="eu-central-1")


# 6. Define the S3 destination
# The object key specifies the destination prefix
# and filename inside the S3 bucket.

bucket_name = "global-trade-lakehouse"
object_key = f"raw/exchange_rates/{filename}"


# 7. Upload the JSON file to S3
# Transfer the local file to the raw landing zone.

s3.upload_file(filename, bucket_name, object_key)


# 8. Confirm successful upload

print(f"Uploaded successfully: {object_key}")