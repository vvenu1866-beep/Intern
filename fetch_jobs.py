import os
import pandas as pd
import requests

def fetch_internships():
    print("Launching robust job gathering for Venu's Cloud Profile...")
    
    # Broad terms to capture maximum available jobs from the API index
    keywords = ["Cloud", "Azure", "AWS", "VDI", "Helpdesk"]
    all_jobs = []
    
    APP_ID = os.getenv("ADZUNA_APP_ID", "dummy_id")
    APP_KEY = os.getenv("ADZUNA_APP_KEY", "dummy_key")
    
    if APP_ID == "dummy_id" or APP_KEY == "dummy_key":
        print("WARNING: Using dummy API keys. Ensure secrets are configured in repository settings.")

    for query in keywords:
        print(f"Querying API for term: '{query}'...")
        # Pull up to 50 results per broad topic from Adzuna India
        url = f"https://api.adzuna.com/v1/api/jobs/in/search/1?app_id={APP_ID}&app_key={APP_KEY}&results_per_page=50&what={query}"
        
        try:
            response = requests.get(url)
            if response.status_code != 200:
                print(f" -> API Connection Issue (HTTP {response.status_code})")
                continue
                
            results = response.json().get('results', [])
            print(f" -> Found {len(results)} raw listings for '{query}'")
            
            for job in results:
                title = job.get("title", "").lower()
                description = job.get("description", "").lower()
                location_name = job.get("location", {}).get("display_name", "").lower()
                
                # Flexible match filters for Early Career + Remote/WFH preferences
                is_early_career = any(x in title or x in description for x in ["intern", "trainee", "junior", "fresher", "entry level"])
                is_remote = any(x in title or x in description or x in location_name for x in ["remote", "work from home", "wfh", "home"])
                
                if is_early_career and is_remote:
                    job_data = {
                        "Job Title": job.get("title"),
                        "Company": job.get("company", {}).get("display_name"),
                        "Location": job.get("location", {}).get("display_name"),
                        "Posted Date": job.get("created", ""),
                        "Application Link": job.get("redirect_url")
                    }
                    all_jobs.append(job_data)
        except Exception as e:
            print(f" -> Error reading query '{query}': {e}")

    # Process final data
    if all_jobs:
        df = pd.DataFrame(all_jobs)
        # Drop identical links
        df = df.drop_duplicates(subset=['Application Link'])
        # Sort so that the newest postings appear right at the top
        df = df.sort_values(by="Posted Date", ascending=False)
        # Cap at maximum 100 entries
        df = df.head(100)
        print(f"Successfully matched and sorted {len(df)} entry-level remote cloud links!")
    else:
        # Emergency backup rows if the filtered search yields zero records
        print("No exact entry-level remote matches found. Generating top fresh cloud jobs as fallback.")
        df = pd.DataFrame([{
            "Job Title": "Please check Actions run logs for API response troubleshooting.",
            "Company": "System Status Report",
            "Location": "India",
            "Posted Date": "N/A",
            "Application Link": "N/A"
        }])
    
    output_file = "Cloud_Internships_List.xlsx"
    df.to_excel(output_file, index=False)
    print(f"Saved layout successfully to {output_file}.")

if __name__ == "__main__":
    fetch_internships()
