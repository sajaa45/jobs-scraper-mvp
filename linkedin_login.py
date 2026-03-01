from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import json
import time
import csv
from datetime import datetime

# Initialize Chrome driver with better compatibility options
chrome_options = Options()
#chrome_options.add_argument("--headless=new")  # Use new headless mode
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)
chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# If you have ChromeDriver in a specific location, update this path:
# driver = webdriver.Chrome("C:\\path\\to\\chromedriver.exe", options=chrome_options)
# Otherwise, it will use the system PATH:
driver = webdriver.Chrome(options=chrome_options)

try:
    # Navigate to LinkedIn
    driver.get("https://www.linkedin.com/login")
    
    # Wait for email input and enter credentials
    email_field = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "username"))
    )
    email_field.send_keys("sagismoussai@gmail.com")  # Replace with your email
    
    # Find and fill password field
    password_field = driver.find_element(By.ID, "password")
    password_field.send_keys("SAJa4567***")  # Replace with your password
    time.sleep(3)
    # Click login button
    login_button = driver.find_element(By.XPATH, "//button[@aria-label='Sign in']")
    login_button.click()
    
    # Wait for page to load after login
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/jobs')]"))
    )
    
    # Navigate to jobs
    jobs_link = driver.find_element(By.XPATH, "//a[contains(@href, '/jobs')]")
    jobs_link.click()
    
    # Wait for jobs page to load
    time.sleep(3)
    print(f"Current URL after clicking jobs: {driver.current_url}")
    
    # Find the "Show all" link
    try:
        show_all_a = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "a[data-view-name='jobs-home-job-alert-board-show-all-button']"))
        )

        href = show_all_a.get_attribute("href")
        print("Show all href:", href)

        # Go directly to it (more stable than clicking)
        driver.get(href)

        # Wait for jobs search page to load
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "main")))
        print("Now at:", driver.current_url)
        time.sleep(3)  # Wait for jobs to render
        
        # Save page source for debugging
        try:
            with open("search_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("Saved search page source to search_page.html")
        except:
            pass
            
    except Exception as e:
        print(f"Could not find or navigate to 'Show all' link: {e}")
        print("Continuing with current page...")
    
    # Extract all job details - try to find job list items
    print("Looking for job listings...")
    
    # Try multiple selectors for job list items
    all_jobs = []
    selectors = [
        "ul.scaffold-layout__list-container li.scaffold-layout__list-item",
        "ul.jobs-search-results__list li",
        "div.jobs-search-results__list-item",
        "li.jobs-search-results__list-item",
        "div.job-card-container",
        "li[class*='job']",
        "div[class*='job-card']"
    ]
    
    for selector in selectors:
        try:
            all_jobs = driver.find_elements(By.CSS_SELECTOR, selector)
            if all_jobs:
                print(f"Found {len(all_jobs)} jobs using selector: {selector}")
                break
        except:
            continue
    
    if not all_jobs:
        raise Exception("Could not find any job listings on the page")
    
    # Extract data from all jobs (or first 10 to avoid too much data)
    jobs_data = []
    max_jobs = min(10, len(all_jobs))  # Limit to 10 jobs
    
    for i, job_element in enumerate(all_jobs[:max_jobs]):
        print(f"\nProcessing job {i+1}/{max_jobs}...")
        
        # Get job title - try multiple selectors
        job_title = None
        title_selectors = [
            "h3.base-search-card__title",
            "a.job-card-list__title",
            "span.job-card-list__title",
            "strong.job-card-list__title",
            "a[id*='job-card-title']",
            "div.job-card-list__title",
            "a.disabled"
        ]
        
        for selector in title_selectors:
            try:
                job_title = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                if job_title:
                    break
            except:
                continue
        
        if not job_title:
            # Last resort - get any link text
            try:
                job_title = job_element.find_element(By.TAG_NAME, "a").text.strip()
            except:
                job_title = "Title not found"
        
        # Get job link
        job_link = "Not available"
        try:
            link_element = job_element.find_element(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
            job_link = link_element.get_attribute('href')
            # Clean up the URL (remove tracking parameters)
            if '?' in job_link:
                job_link = job_link.split('?')[0]
        except:
            pass
        
        # Get company name - try multiple selectors
        company_name = "Not specified"
        company_selectors = [
            "div.artdeco-entity-lockup__subtitle span",
            "div.artdeco-entity-lockup__subtitle",
            "h4.base-search-card__subtitle",
            "a.job-card-container__company-name"
        ]
        
        for selector in company_selectors:
            try:
                company_name = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                if company_name:
                    break
            except:
                continue
        
        # Get location - try multiple selectors
        location = "Not specified"
        location_selectors = [
            "ul.job-card-container__metadata-wrapper li span",
            "div.artdeco-entity-lockup__caption span",
            "span.job-search-card__location",
            "span.job-card-container__metadata-item"
        ]
        
        for selector in location_selectors:
            try:
                location = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                if location:
                    break
            except:
                continue
        
        # Get job description/snippet - need to click on job to see description
        description = "Not available"
        try:
            # Click on the job to load its details
            job_element.click()
            time.sleep(2)  # Wait for details to load
            
            # Try to get the full job description from the detail panel
            desc_selectors = [
                "div.jobs-description__content div.show-more-less-html__markup",
                "div.jobs-description-content__text",
                "article.jobs-description__container",
                "div.jobs-box__html-content",
                "div.jobs-description"
            ]
            
            for selector in desc_selectors:
                try:
                    desc_elem = driver.find_element(By.CSS_SELECTOR, selector)
                    description = desc_elem.text.strip()
                    if description and len(description) > 50:  # Make sure it's actual content
                        break
                except:
                    continue
            
            if not description or description == job_title:
                description = "Not available"
        except Exception as e:
            print(f"Could not get description: {e}")
            description = "Not available"
        
        # Add to jobs list
        jobs_data.append({
            "job_number": i + 1,
            "job_title": job_title,
            "company_name": company_name,
            "location": location,
            "job_link": job_link,
            "description_snippet": description
        })
    
    # Print all jobs as JSON
    print("\n" + "="*50)
    print(f"EXTRACTED {len(jobs_data)} JOBS:")
    print("="*50)
    print(json.dumps(jobs_data, indent=2, ensure_ascii=False))
    
    # Save to CSV file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"linkedin_jobs_{timestamp}.csv"
    
    with open(csv_filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        if jobs_data:
            fieldnames = ['job_number', 'job_title', 'company_name', 'location', 'job_link', 'description_snippet']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
            
            writer.writeheader()
            writer.writerows(jobs_data)
            
            print(f"\n✓ Saved {len(jobs_data)} jobs to {csv_filename}")
        else:
            print("\nNo jobs to save to CSV")
        
        
    
except Exception as e:
    print(f"An error occurred: {e}")
    
finally:
    driver.quit()
