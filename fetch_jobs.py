import os
import pandas as pd
import requests

def fetch_internships():
    print("Searching for Cloud & VDI Internship links...")
    
    # We will search across key terms matching the resume's core competencies
    keywords = [
        "Cloud Engineer Internship", 
        "Azure Internship", 
        "AWS Internship", 
        "VDI Support Internship", 
        "Junior Cloud Engineer"
    ]
    
    all_jobs = []
    
    # Using the Adzuna API (Free tier, easily lets you fetch up to 100+ results)
    # Get your free App ID and Key from developer.adzuna.com
    APP_ID = os.getenv("ADZUNA_APP_ID", "dummy_id")
    APP_KEY = os.getenv("ADZUNA_APP_KEY", "dummy_key")
    
    for query in keywords:
        # Fetching 20 jobs per keyword to hit the ~100 target max
        url = f"https://api.adzuna.com/v1/api/jobs/in/search/1?app_id={APP_ID}&app_key={APP_KEY}&results_per_page=20&what={query}"
        
        try:
            response = requests.get(url).json()
            results = response.get('results', [])
            
            for job in results:
                job_data = {
                    "Job Title": job.get("title"),
                    "Company": job.get("company", {}).get("display_name"),
                    "Location": job.get("location", {}).get("display_name"),
                    "Category": job.get("category", {}).get("label"),
                    "Application Link": job.get("redirect_url")
                }
                all_jobs.append(job_data)
        except Exception as e:
            print(f"Skipping query '{query}' due to error: {e}")

    # Remove duplicates if any overlap occurs
    df = pd.DataFrame(all_jobs).drop_duplicates(subset=['Application Link'])
    
    # Limit to maximum 100 listings
    df = df.head(100)
    
    # Save to Excel
    output_file = "Cloud_Internships_List.xlsx"
    df.to_excel(output_file, index=False)
    print(f"Successfully collected {len(df)} internships and saved to {output_file}")

if __name__ == "__main__":
    fetch_internships()
