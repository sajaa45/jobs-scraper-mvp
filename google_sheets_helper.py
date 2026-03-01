import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
from datetime import datetime
import os

def save_to_google_sheets(jobs_data, credentials_dict, keywords="", work_mode=""):
    """
    Save jobs data to Google Sheets
    
    Args:
        jobs_data: List of job dictionaries
        credentials_dict: Google service account credentials as dictionary
        keywords: Job keywords for worksheet name
        work_mode: Work mode (Remote/On-site/Hybrid) for worksheet name
    
    Returns:
        URL of the created Google Sheet
    """
    try:
        # Define the scope
        scope = ['https://spreadsheets.google.com/feeds',
                 'https://www.googleapis.com/auth/drive']
        
        # Authenticate using service account
        creds = ServiceAccountCredentials.from_json_keyfile_dict(credentials_dict, scope)
        client = gspread.authorize(creds)
        
        # Get the spreadsheet ID from environment variable
        spreadsheet_id = os.getenv('GOOGLE_SHEET_ID')
        
        if spreadsheet_id:
            # Open existing spreadsheet
            try:
                spreadsheet = client.open_by_key(spreadsheet_id)
                
                # Create worksheet name based on user input
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                worksheet_name = f"Jobs {keywords}"
                if work_mode and work_mode != "All":
                    worksheet_name += f" {work_mode}"
                worksheet_name += f" - {timestamp}"
                
                # Truncate if too long (max 100 chars for Google Sheets)
                if len(worksheet_name) > 100:
                    worksheet_name = worksheet_name[:97] + "..."
                
                # Add new worksheet
                worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=100, cols=10)
                
            except Exception as e:
                raise Exception(f"Could not open spreadsheet. Make sure the service account has access to it. Error: {str(e)}")
        else:
            raise Exception("GOOGLE_SHEET_ID not found in .env file. Please create a Google Sheet manually and add its ID to .env")
        
        # Convert jobs data to DataFrame
        df = pd.DataFrame(jobs_data)
        
        # Update the worksheet with data
        worksheet.update([df.columns.values.tolist()] + df.values.tolist())
        
        # Format the header row
        worksheet.format('A1:F1', {
            "backgroundColor": {"red": 0.04, "green": 0.4, "blue": 0.76},
            "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
            "horizontalAlignment": "CENTER"
        })
        
        # Auto-resize columns
        worksheet.columns_auto_resize(0, len(df.columns))
        
        return spreadsheet.url
        
    except Exception as e:
        raise Exception(f"Failed to save to Google Sheets: {str(e)}")


