import os
import requests
from dotenv import load_dotenv

load_dotenv()

app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
params = {
    "app_id": app_id,
    "app_key": app_key,
    "results_per_page": 5,
    "what": "python developer",
    "where": "Chennai"
}

response = requests.get(url, params=params)
print("Status code:", response.status_code)
print(response.json())