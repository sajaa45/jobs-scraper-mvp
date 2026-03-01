"""
Test script to verify Google Sheets access
"""
import json
import os
from dotenv import load_dotenv
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Load environment variables
load_dotenv()

def test_google_sheets_access():
    print("=" * 60)
    print("Testing Google Sheets Access")
    print("=" * 60)
    
    # Step 1: Load credentials
    print("\n1. Loading credentials.json...")
    try:
        with open('credentials.json', 'r') as f:
            creds_dict = json.load(f)
        print("   ✅ credentials.json loaded successfully")
        print(f"   Service Account Email: {creds_dict.get('client_email')}")
    except Exception as e:
        print(f"   ❌ Error loading credentials.json: {e}")
        return
    
    # Step 2: Get Sheet ID from .env
    print("\n2. Loading GOOGLE_SHEET_ID from .env...")
    sheet_id = os.getenv('GOOGLE_SHEET_ID')
    if sheet_id:
        print(f"   ✅ Sheet ID found: {sheet_id}")
    else:
        print("   ❌ GOOGLE_SHEET_ID not found in .env file")
        print("   Please add: GOOGLE_SHEET_ID=your_sheet_id")
        return
    
    # Step 3: Authenticate
    print("\n3. Authenticating with Google Sheets API...")
    try:
        scope = ['https://spreadsheets.google.com/feeds',
                 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
        client = gspread.authorize(creds)
        print("   ✅ Authentication successful")
    except Exception as e:
        print(f"   ❌ Authentication failed: {e}")
        return
    
    # Step 4: Try to open the spreadsheet
    print("\n4. Attempting to open spreadsheet...")
    try:
        spreadsheet = client.open_by_key(sheet_id)
        print(f"   ✅ Spreadsheet opened successfully!")
        print(f"   Title: {spreadsheet.title}")
        print(f"   URL: {spreadsheet.url}")
    except Exception as e:
        print(f"   ❌ Failed to open spreadsheet: {e}")
        print("\n   Troubleshooting:")
        print(f"   - Make sure you shared the sheet with: {creds_dict.get('client_email')}")
        print("   - Check that the Sheet ID in .env is correct")
        print("   - Verify the service account has 'Editor' permission")
        return
    
    # Step 5: List existing worksheets
    print("\n5. Listing existing worksheets...")
    try:
        worksheets = spreadsheet.worksheets()
        print(f"   ✅ Found {len(worksheets)} worksheet(s):")
        for ws in worksheets:
            print(f"      - {ws.title} ({ws.row_count} rows x {ws.col_count} cols)")
    except Exception as e:
        print(f"   ❌ Failed to list worksheets: {e}")
        return
    
    # Step 6: Try to create a test worksheet
    print("\n6. Creating a test worksheet...")
    try:
        test_ws = spreadsheet.add_worksheet(title="Test Access", rows=10, cols=5)
        print(f"   ✅ Test worksheet created successfully!")
        
        # Write some test data
        test_ws.update('A1', [['Test', 'Data', 'From', 'Python', 'Script']])
        print("   ✅ Test data written successfully!")
        
        # Clean up - delete the test worksheet
        spreadsheet.del_worksheet(test_ws)
        print("   ✅ Test worksheet deleted (cleanup)")
        
    except Exception as e:
        print(f"   ❌ Failed to create test worksheet: {e}")
        return
    
    # Success!
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("\nYour Google Sheets integration is working correctly.")
    print("You can now use the 'Save to Google Sheets' feature in the app.")
    print("=" * 60)

if __name__ == "__main__":
    test_google_sheets_access()
