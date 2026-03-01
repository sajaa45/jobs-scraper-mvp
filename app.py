import streamlit as st
import pandas as pd
from datetime import datetime
import os
import json
from dotenv import load_dotenv
from linkedin_scraper import scrape_linkedin_jobs
from google_sheets_helper import save_to_google_sheets

# Load environment variables
load_dotenv()

# Configure pandas to not truncate data
pd.set_option('display.max_colwidth', None)
pd.set_option('display.max_columns', None)

# Initialize session state
if 'jobs_data' not in st.session_state:
    st.session_state.jobs_data = None
if 'scraping_done' not in st.session_state:
    st.session_state.scraping_done = False
if 'search_keywords' not in st.session_state:
    st.session_state.search_keywords = ""
if 'search_work_mode' not in st.session_state:
    st.session_state.search_work_mode = ""

# Load credentials
def load_google_credentials():
    """Load Google service account credentials from credentials.json"""
    try:
        if os.path.exists('credentials.json'):
            with open('credentials.json', 'r') as f:
                return json.load(f)
        else:
            return None
    except Exception as e:
        st.error(f"Error loading credentials: {str(e)}")
        return None

def load_linkedin_credentials():
    """Load LinkedIn credentials from .env file"""
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')
    return email, password

google_creds = load_google_credentials()
linkedin_email, linkedin_password = load_linkedin_credentials()

# Page config
st.set_page_config(
    page_title="LinkedIn Job Scraper",
    page_icon="💼",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #0A66C2;
        color: white;
        font-weight: bold;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
    }
    .stButton>button:hover {
        background-color: #004182;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("💼 LinkedIn Job Scraper")
st.markdown("---")

# Sidebar for credentials
with st.sidebar:
    st.header("🔐 LinkedIn Credentials")
    
    if linkedin_email and linkedin_password:
        st.success("✅ Credentials loaded from .env file")
        st.caption(f"Email: {linkedin_email}")
    else:
        st.warning("⚠️ No .env file found")
        st.caption("Add .env file with LINKEDIN_EMAIL and LINKEDIN_PASSWORD")
    
    st.markdown("---")
    
    # Show Google Sheets status
    st.header("📊 Google Sheets")
    if google_creds:
        st.success("✅ Credentials loaded from credentials.json")
    else:
        st.warning("⚠️ No credentials.json found in project folder")
        st.caption("Add credentials.json to enable Google Sheets export")
    
    st.markdown("---")
    st.caption("⚠️ Your credentials are only used for this session and not stored.")

# Main content
col1, col2 = st.columns(2)

with col1:
    st.subheader("🔍 Search Filters")
    keywords = st.text_input("Job Keywords", placeholder="e.g., Marketing Specialist, Data Analyst")
    location = st.text_input("Location", placeholder="e.g., New York, London, Remote")

with col2:
    st.subheader("⚙️ Job Preferences")
    job_type = st.multiselect(
        "Job Type",
        ["Full-time", "Part-time", "Contract", "Temporary", "Internship"],
        default=["Full-time"]
    )
    
    work_mode = st.selectbox(
        "Work Mode",
        ["All", "Remote", "On-site", "Hybrid"]
    )

# Advanced options
with st.expander("🎯 Advanced Options"):
    max_jobs = st.slider("Maximum number of jobs to scrape", 5, 50, 10)
    headless = st.checkbox("Run in headless mode (no browser window)", value=True)

st.markdown("---")

# Scrape button
if st.button("🚀 Start Scraping"):
    if not linkedin_email or not linkedin_password:
        st.error("❌ LinkedIn credentials not found. Please add .env file with LINKEDIN_EMAIL and LINKEDIN_PASSWORD.")
    elif not keywords:
        st.error("❌ Please enter job keywords to search.")
    else:
        with st.spinner("🔄 Scraping LinkedIn jobs... This may take a minute."):
            try:
                # Call scraper function
                jobs_data = scrape_linkedin_jobs(
                    email=linkedin_email,
                    password=linkedin_password,
                    keywords=keywords,
                    location=location,
                    job_type=job_type,
                    work_mode=work_mode,
                    max_jobs=max_jobs,
                    headless=headless
                )
                
                # Store in session state
                st.session_state.jobs_data = jobs_data
                st.session_state.scraping_done = True
                st.session_state.search_keywords = keywords
                st.session_state.search_work_mode = work_mode
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
                st.info("💡 Tip: Make sure your LinkedIn credentials are correct and try again.")

# Display results if scraping is done
if st.session_state.scraping_done and st.session_state.jobs_data:
    jobs_data = st.session_state.jobs_data
    
    if jobs_data:
        st.success(f"✅ Successfully scraped {len(jobs_data)} jobs!")
        
        # Display results
        st.subheader("📊 Results")
        df = pd.DataFrame(jobs_data)
        
        # Display as table
        st.dataframe(df, use_container_width=True)
        
        # Export options
        st.subheader("💾 Export Options")
        col_export1, col_export2 = st.columns(2)
        
        with col_export1:
            # CSV Download button
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_filename = f"linkedin_jobs_{timestamp}.csv"
            
            csv_data = df.to_csv(
                index=False,
                encoding='utf-8-sig',
                quoting=1,
                escapechar='\\',
                doublequote=True
            ).encode('utf-8-sig')
            
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=csv_filename,
                mime="text/csv",
                use_container_width=True
            )
        
        with col_export2:
            # Google Sheets button
            if google_creds:
                if st.button("📊 Save to Google Sheets", use_container_width=True, key="save_to_sheets"):
                    with st.spinner("Saving to Google Sheets..."):
                        try:
                            sheet_url = save_to_google_sheets(
                                jobs_data, 
                                google_creds,
                                keywords=st.session_state.search_keywords,
                                work_mode=st.session_state.search_work_mode
                            )
                            st.success("✅ Saved to Google Sheets!")
                            st.markdown(f"[🔗 Open Google Sheet]({sheet_url})")
                        except Exception as e:
                            st.error(f"❌ Failed to save: {str(e)}")
            else:
                st.button(
                    "📊 Save to Google Sheets",
                    disabled=True,
                    help="Add credentials.json to project folder first",
                    use_container_width=True
                )
        
        # Show some stats
        st.subheader("📈 Statistics")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Jobs", len(jobs_data))
        with col2:
            unique_companies = df['company_name'].nunique()
            st.metric("Unique Companies", unique_companies)
        with col3:
            with_location = df[df['location'] != 'Not specified'].shape[0]
            st.metric("Jobs with Location", with_location)
    else:
        st.warning("⚠️ No jobs found. Try different search criteria.")

# Footer
st.markdown("---")
st.caption("Built with Streamlit • LinkedIn Job Scraper")
