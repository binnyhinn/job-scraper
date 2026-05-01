import requests
import csv

def search_jobs(keywords):
    url = "https://remoteok.com/api"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    print("Fetching jobs...")
    response = requests.get(url, headers=headers)
    jobs = response.json()
    
    all_jobs = []
    
    for keyword in keywords:
        filtered = [j for j in jobs if isinstance(j, dict) and keyword.lower() in str(j.get("tags", "")).lower()]
        print(f"'{keyword}' jobs found: {len(filtered)}")
        all_jobs.extend(filtered)
    
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        if job.get("id") not in seen:
            seen.add(job.get("id"))
            unique_jobs.append(job)
    
    print(f"Total unique jobs: {len(unique_jobs)}")
    
    with open("jobs.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Title", "Company", "Location", "Tags", "Link"])
        
        for job in unique_jobs:
            writer.writerow([
                job.get("position", "N/A"),
                job.get("company", "N/A"),
                job.get("location", "Remote"),
                ", ".join(job.get("tags", [])),
                job.get("url", "N/A")
            ])
    
    print("Saved to jobs.csv")

search_jobs(["python", "machine learning", "ai"])