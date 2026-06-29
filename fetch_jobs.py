import os
import pandas as pd
import requests
from datetime import datetime, timedelta

def fetch_internships():
    print("Searching for recent Remote Cloud & VDI Internships (posted within 72 hours)...")
    
    # Core search queries based on Venu Vellasiri's profile
    keywords = [
        "Cloud Engineer Internship", 
        "Azure Internship", 
        "AWS Internship", 
        "VDI Support Internship", 
        "Junior Cloud Engineer"
    ]
    
    all_jobs = []
    
    APP_ID = os.getenv("ADZUNA_APP_ID", "dummy_id")
    APP_KEY = os.getenv("ADZUNA_APP_KEY", "dummy_key")
    
    # 72 hours threshold calculation
    time_threshold = datetime.utcnow() - timedelta(hours=72)
    
    for query in keywords:
        # Appending 'remote' to the query forces the engine to target work-from-home options
        remote_query = f"{query} remote"
        url = f"https://api.adzuna.com/v1/api/jobs/in/search/1?app_id={APP_ID}&app_key={APP_KEY}&results_per_page=50&what={remote_query}"
        
        try:
            response = requests.get(url).json()
            results = response.get('results', [])
            
            for job in results:
                # Parse creation date (Format example: '2026-06-28T14:30:00Z')
                created_str = job.get("created", "")
                try:
                    # Formatting stripping out the 'Z' to turn it into a comparable datetime object
                    created_dt = datetime.strptime(created_str.replace("Z", ""), "%Y-%m-%dT%H:%M:%S")
                except ValueError:
                    continue # Skip parsing if the date string is malformed
                
                # Check if the posting falls within the 72 hours limit
                if created_dt >= time_threshold:
                    job_data = {
                        "Job Title": job.get("title"),
                        "Company": job.get("company", {}).get("display_name"),
                        "Location": job.get("location", {}).get("display_name"),
                        "Posted Date (UTC)": created_str,
                        "Application Link": job.get("redirect_url")
                    }
                    all_jobs.append(job_data)
        except Exception as e:
            print(f"Skipping query '{query}' due to error: {e}")

    if all_jobs:
        # Clean duplicates
        df = pd.DataFrame(all_jobs).drop_duplicates(subset=['Application Link'])
        
        # Enforce maximum 100 limit
        df = df.head(100)
    else:
        # Fallback if strict 72hr + remote parameter yielded 0 fresh logs
        df = pd.DataFrame(columns=["Job Title", "Company", "Location", "Posted Date (UTC)", "Application Link"])
        print("No matches found within the strict 72-hour window right now.")
    
    output_file = "Cloud_Internships_List.xlsx"
    df.to_excel(output_file, index=False)
    print(f"Process complete. Collected {len(df)} fresh work-from-home internships and saved to {output_file}")

if __name__ == "__main__":
    fetch_internships()
