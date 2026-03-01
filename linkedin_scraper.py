from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

def scrape_linkedin_jobs(email, password, keywords="", location="", job_type=None, work_mode="All", max_jobs=10, headless=True):
    """
    Scrape LinkedIn jobs based on search criteria
    
    Args:
        email: LinkedIn email
        password: LinkedIn password
        keywords: Job search keywords
        location: Job location
        job_type: List of job types (Full-time, Part-time, etc.)
        work_mode: Remote, On-site, Hybrid, or All
        max_jobs: Maximum number of jobs to scrape
        headless: Run browser in headless mode
    
    Returns:
        List of job dictionaries
    """
    
    # Initialize Chrome driver
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    jobs_data = []
    
    try:
        # Navigate to LinkedIn login
        driver.get("https://www.linkedin.com/login")
        
        # Login
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        email_field.send_keys(email)
        
        password_field = driver.find_element(By.ID, "password")
        password_field.send_keys(password)
        time.sleep(2)
        
        login_button = driver.find_element(By.XPATH, "//button[@aria-label='Sign in']")
        login_button.click()
        
        # Wait for login to complete
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/jobs')]"))
        )
        
        # Navigate to jobs
        jobs_link = driver.find_element(By.XPATH, "//a[contains(@href, '/jobs')]")
        jobs_link.click()
        time.sleep(3)
        
        # Build search URL with filters
        search_url = "https://www.linkedin.com/jobs/search/?"
        params = []
        
        if keywords:
            params.append(f"keywords={keywords.replace(' ', '%20')}")
        
        if location:
            params.append(f"location={location.replace(' ', '%20')}")
        
        # Job type mapping
        job_type_map = {
            "Full-time": "F",
            "Part-time": "P",
            "Contract": "C",
            "Temporary": "T",
            "Internship": "I"
        }
        
        if job_type:
            type_codes = [job_type_map.get(jt) for jt in job_type if jt in job_type_map]
            if type_codes:
                params.append(f"f_JT={','.join(type_codes)}")
        
        # Work mode mapping
        work_mode_map = {
            "Remote": "2",
            "On-site": "1",
            "Hybrid": "3"
        }
        
        if work_mode and work_mode != "All":
            mode_code = work_mode_map.get(work_mode)
            if mode_code:
                params.append(f"f_WT={mode_code}")
        
        # Combine all parameters
        if params:
            search_url += "&".join(params)
            driver.get(search_url)
            time.sleep(3)
            print(f"Searching with URL: {search_url}")
        else:
            # Try to click "Show all" if no search parameters
            try:
                show_all_link = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a[data-view-name='jobs-home-job-alert-board-show-all-button']"))
                )
                href = show_all_link.get_attribute("href")
                driver.get(href)
                WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "main")))
                time.sleep(3)
            except:
                pass
        
        # Find all job listings and extract data while scrolling
        print(f"Loading and extracting jobs (target: {max_jobs})...")
        
        # Wait for jobs to load initially
        time.sleep(3)
        
        jobs_data = []
        processed_job_ids = set()  # Track which jobs we've already processed
        
        scroll_attempts = 0
        max_scroll_attempts = 25
        no_change_count = 0
        
        while scroll_attempts < max_scroll_attempts and len(jobs_data) < max_jobs:
            # Find all current job elements
            all_jobs = []
            selectors = [
                "div.job-card-container",
                "ul.scaffold-layout__list-container li.scaffold-layout__list-item",
                "ul.jobs-search-results__list li",
                "div.jobs-search-results__list-item",
                "li.jobs-search-results__list-item"
            ]
            
            for selector in selectors:
                try:
                    all_jobs = driver.find_elements(By.CSS_SELECTOR, selector)
                    if all_jobs:
                        break
                except:
                    continue
            
            # Process new jobs
            new_jobs_found = 0
            for i, job_element in enumerate(all_jobs):
                if len(jobs_data) >= max_jobs:
                    break
                
                # Create a unique ID for this job to avoid duplicates
                try:
                    job_id = job_element.get_attribute('data-job-id') or str(i)
                    if job_id in processed_job_ids:
                        continue
                    processed_job_ids.add(job_id)
                except:
                    continue
                
                # Extract job data
                try:
                    # Get job title
                    job_title = "Title not found"
                    title_selectors = ["a.disabled", "h3.base-search-card__title", "a.job-card-list__title", "span.job-card-list__title"]
                    for selector in title_selectors:
                        try:
                            job_title = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                            if job_title:
                                break
                        except:
                            continue
                    
                    # Get job link
                    job_link = "Not available"
                    try:
                        link_element = job_element.find_element(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
                        job_link = link_element.get_attribute('href')
                        if '?' in job_link:
                            job_link = job_link.split('?')[0]
                    except:
                        pass
                    
                    # Get company name
                    company_name = "Not specified"
                    company_selectors = ["div.artdeco-entity-lockup__subtitle span", "div.artdeco-entity-lockup__subtitle", "h4.base-search-card__subtitle"]
                    for selector in company_selectors:
                        try:
                            company_name = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                            if company_name:
                                break
                        except:
                            continue
                    
                    # Get location
                    job_location = "Not specified"
                    location_selectors = ["ul.job-card-container__metadata-wrapper li span", "div.artdeco-entity-lockup__caption span"]
                    for selector in location_selectors:
                        try:
                            job_location = job_element.find_element(By.CSS_SELECTOR, selector).text.strip()
                            if job_location:
                                break
                        except:
                            continue
                    
                    jobs_data.append({
                        "job_number": len(jobs_data) + 1,
                        "job_title": job_title,
                        "company_name": company_name,
                        "location": job_location,
                        "job_link": job_link,
                        "description_snippet": "Not available"  # Skip description for speed
                    })
                    
                    new_jobs_found += 1
                    
                except Exception as e:
                    continue
            
            current_count = len(jobs_data)
            print(f"  Scroll {scroll_attempts + 1}: Extracted {current_count} jobs (found {new_jobs_found} new)")
            
            # If we have enough jobs, stop
            if current_count >= max_jobs:
                print(f"  ✓ Reached target of {max_jobs} jobs")
                break
            
            # Scroll to load more - use multiple strategies
            try:
                # Strategy 1: Scroll to the last job element
                if all_jobs and len(all_jobs) > 0:
                    last_job = all_jobs[-1]
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'auto', block: 'center'});", last_job)
                    time.sleep(1)
            except:
                pass
            
            # Strategy 2: Find and scroll the job list container
            try:
                job_list_container = driver.find_element(By.CSS_SELECTOR, "div.jobs-search-results-list")
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollTop + 1000;", job_list_container)
            except:
                # Fallback: scroll the window
                driver.execute_script("window.scrollBy(0, 2000);")
            
            time.sleep(4)  # Increased wait time for LinkedIn to load more jobs
            
            # If no new jobs found
            if new_jobs_found == 0:
                no_change_count += 1
                
                # Try clicking "See more" or "Next" button
                if no_change_count == 2:
                    button_clicked = False
                    try:
                        # Try different button selectors
                        button_selectors = [
                            "//button[contains(text(), 'See more')]",
                            "//button[contains(text(), 'Show more')]",
                            "//button[@aria-label='Load more results']",
                            "//button[contains(@class, 'infinite-scroller__show-more-button')]",
                            "//button[@aria-label='View next page']",
                            "//button[contains(@aria-label, 'Page') and contains(@aria-label, 'next')]",
                            "//li[@data-test-pagination-page-btn]//button[contains(@aria-label, 'Page')]",
                            "//button[contains(@class, 'artdeco-pagination__button--next')]"
                        ]
                        
                        for btn_sel in button_selectors:
                            try:
                                see_more = driver.find_element(By.XPATH, btn_sel)
                                driver.execute_script("arguments[0].click();", see_more)
                                print(f"  ✓ Clicked pagination button")
                                time.sleep(5)  # Wait longer for page to load
                                no_change_count = 0
                                button_clicked = True
                                break
                            except:
                                continue
                        
                        # If no button found, try clicking pagination numbers
                        if not button_clicked:
                            try:
                                # Find all pagination buttons
                                pagination_buttons = driver.find_elements(By.XPATH, "//button[@data-test-pagination-page-btn]")
                                for btn in pagination_buttons:
                                    # Check if it's not the current page
                                    if "active" not in btn.get_attribute("class"):
                                        driver.execute_script("arguments[0].click();", btn)
                                        print(f"  ✓ Clicked next page number")
                                        time.sleep(5)
                                        no_change_count = 0
                                        button_clicked = True
                                        break
                            except:
                                pass
                    except:
                        pass
                
                # If still no change after 5 attempts, stop
                if no_change_count >= 5:
                    print("  ⚠ No more jobs loading, stopping...")
                    break
            else:
                no_change_count = 0
            
            scroll_attempts += 1
        
        print(f"✓ Total jobs extracted: {len(jobs_data)}")
        
    except Exception as e:
        raise Exception(f"Scraping failed: {str(e)}")
    
    finally:
        driver.quit()
    
    return jobs_data

    return jobs_data
