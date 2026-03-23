import requests
from bs4 import BeautifulSoup
import json
import time
import random
from datetime import datetime

def scrape_infopark():
    all_jobs = []
    # Using a session to handle cookies and look like a real browser session
    session = requests.Session()
    
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/119.0"
    ]

    print("Starting scrape...")

    for page_num in range(1, 23):
        url = f"https://infopark.in/companies/job-search?page={page_num}"
        headers = {"User-Agent": random.choice(user_agents)}
        
        try:
            print(f"Fetching page {page_num}...")
            response = session.get(url, headers=headers, timeout=15)
            
            # Check for Rate Limiting (429)
            if response.status_code == 429:
                print("Rate limited! Waiting 30 seconds...")
                time.sleep(30)
                continue
                
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            job_table = soup.find('table', class_='table')
            if not job_table:
                continue

            rows = job_table.find('tbody').find_all('tr')
            now = datetime.now() # Get current time
            
            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 5:
                    date_str = cells[0].get_text(strip=True)
                    
                    try:
                        dt_obj = datetime.strptime(date_str, "%d-%m-%Y")
                        ts = dt_obj.timestamp()
                        # Check if posted within the last 24 hours (86400 seconds)
                        is_new = (now - dt_obj).days <= 1
                    except:
                        ts = 0
                        is_new = False

                    link_tag = cells[4].find('a')
                    all_jobs.append({
                        "date": date_str,
                        "date_obj": ts,
                        "is_new": is_new,  # New boolean flag
                        "title": cells[1].get_text(strip=True),
                        "company": cells[2].get_text(strip=True),
                        "last_date": cells[3].get_text(strip=True),
                        "link": link_tag['href'] if link_tag else "#"
                    })
            # Random "human-like" delay between 1 and 3 seconds
            time.sleep(random.uniform(1.0, 3.0))

        except Exception as e:
            print(f"Error on page {page_num}: {e}")
            continue

    # Sort descending by date
    all_jobs.sort(key=lambda x: x['date_obj'], reverse=True)
    
    # Clean up the sorting helper before saving
    for job in all_jobs:
        del job['date_obj']
    
    with open('jobs.json', 'w') as f:
        json.dump(all_jobs, f, indent=4)
        
    print(f"Scrape complete! {len(all_jobs)} jobs saved.")

if __name__ == "__main__":
    scrape_infopark()