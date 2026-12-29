import requests 
import json 
from datetime import datetime, timezone
import boto3

url = "https://api.frankfurter.dev/v2/currencies"

response = requests.get(url)
response.raise_for_status()

data = response.json()
timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
filename = f"currencies_{timestamp}.json"
with open(filename, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

s3 = boto3.client("s3", region_name="eu-central-1")
s3.upload_file(filename, "global-trade-lakehouse", f"raw/currencies/{filename}")
print(f"Uploaded successfully: {filename}")