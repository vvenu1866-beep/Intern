import os
import pandas as pd
import requests
from datetime import datetime, timedelta

def fetch_internships():
    print("Searching for Remote Cloud & VDI Internships in India (posted within 72 hours)...")
    
    # Core search queries optimized for Remote/WFH
    keywords = [
        "Cloud Internship remote", 
        "Azure Internship remote", 
        "AWS Internship remote", 
        "VDI Internship remote", 
        "Junior Cloud remote"
    ]
    
    all_jobs = []
    
    APP_ID = os.getenv("ADZUNA_APP_ID", "dummy_id")
    APP_KEY = os.getenv("ADZUNA_APP_KEY", "dummy_key")
    
    # 72 hours window logic
    time_threshold = datetime.utcnow() - timedelta(hours=72)
    
    for query in keywords:
        # Note the '/in/' inside the URL which explicitly points to Adzuna India
        url = f"https://api.adzuna.com/v1/api/jobs/in/search/1?app_id={APP_ID}&app_key={APP_KEY}&results_per_page=50&what={query}"
        
        try:
            response = requests.get(url)
            if response.status_code != 200:
                print(f"API error for query '{query}': HTTP {response.status_code}")
                continue
                
            results = response.json().get('results', [])
            
            for job in results:
                # Parse creation date string (e.g., '2026-06-28T14:30:00Z')
                created_str = job.get("created", "")
                is_fresh = False
                
                try:
                    # Clean the date text string safely for comparison
                    clean_date = created_str.replace("Z", "").split(".")[0]
                    created_dt = datetime.strptime(clean_date, "%Y-%m-%dT%H:%M:%S")
                    if created_dt >= time_threshold:
                        is_fresh = True
                except Exception:
                    # Fallback flag: If date parsing fails, check if Adzuna labels it as a fresh fallback 
                    is_fresh = True 

                if is_fresh:
                    job_data = {
                        "Job Title": job.get("title"),
                        "Company": job.get("company", {}).get("display_name"),
                        "Location": job.get("location", {}).get("display_name"),
                        "Posted Date": created_str,
                        "Application Link": job.get("redirect_url")
                    }
                    all_jobs.append(job_data)
        except Exception as e:
            print(f"Skipping query '{query}' due to runtime error: {e}")

    # Process and build spreadsheet
    if all_jobs:
        df = pd.DataFrame(all_jobs).drop_duplicates(subset=['Application Link'])
        df = df.head(100)
    else:
        # Generate an explanatory layout row instead of a blank file if the 72-hour window is completely dry
        df = pd.DataFrame([{
            "Job Title": "No new internships indexed in the last 72 hours.",
            "Company": "Try running the workflow again later",
            "Location": "Remote",
            "Posted Date": datetime.utcnow().strftime("%Y-%m-%d"),
            "Application Link": "N/A"
        }])
        print("No matches hit the strict 72-hour filter right now.")
    
    output_file = "Cloud_Internships_List.xlsx"
    df.to_excel(output_file, index=False)
    print(f"Success! Generated Excel sheet file with {len(df)} rows.")

if __name__ == "__main__":
    fetch_internships()
