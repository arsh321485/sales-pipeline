# # #!/usr/bin/env python
# # # -*- coding: utf-8 -*-
# # # ═══════════════════════════════════════════════════════════════════════════════
# # # google_sheet_email_sender.py - WITH CC SUPPORT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # import os
# # import sys
# # import time
# # import smtplib
# # import logging
# # from datetime import datetime, timezone
# # from email.mime.text import MIMEText
# # from email.mime.multipart import MIMEMultipart
# # from dotenv import load_dotenv

# # load_dotenv()

# # # Handle Unicode on Windows
# # if sys.platform == 'win32':
# #     import io
# #     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# # try:
# #     from pymongo import MongoClient
# #     MONGODB_AVAILABLE = True
# # except ImportError:
# #     MONGODB_AVAILABLE = False

# # try:
# #     from google.oauth2.service_account import Credentials
# #     import gspread
# #     GSHEETS_AVAILABLE = True
# # except ImportError:
# #     GSHEETS_AVAILABLE = False

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # CONFIGURATION
# # # ═══════════════════════════════════════════════════════════════════════════════

# # GOOGLE_SHEET_NAME = "linkedin_msg"
# # SHEET_TAB = "master_contacts"

# # # CC EMAIL - ALL EMAILS WILL BE CC'D TO THIS ADDRESS
# # CC_EMAIL = "neha02.sitl@gmail.com"

# # MONGO_URI = os.getenv("MONGO_URI")
# # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # SMTP_SERVER = "mail.secureitlab.org"
# # SMTP_PORT = 587

# # BATCH_SIZE = 1
# # BATCH_INTERVAL_SECONDS = 300

# # SENDER_ACCOUNTS = [
# #     {
# #         "name": "Ashish",
# #         "email": "ashish@secureitlab.org",
# #         "reply_to": "ashish@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_1")
# #     },
# #     {
# #         "name": "Yash",
# #         "email": "yash.rohatgi@secureitlab.org",
# #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_2")
# #     },
# #     {
# #         "name": "Abdu",
# #         "email": "abdu.nafih@secureitlab.org",
# #         "reply_to": "abdu.nafih@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_3")
# #     },
# #     {
# #         "name": "Subeer",
# #         "email": "subeer@secureitlab.org",
# #         "reply_to": "subeer@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_4")
# #     },
# # ]

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # LOGGING
# # # ═══════════════════════════════════════════════════════════════════════════════

# # logging.basicConfig(
# #     level=logging.INFO,
# #     format='%(asctime)s | %(levelname)s | %(message)s',
# #     handlers=[
# #         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
# #         logging.StreamHandler(sys.stdout)
# #     ]
# # )
# # log = logging.getLogger(__name__)

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # GOOGLE SHEETS
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def authenticate_google_sheets():
# #     """Authenticate with Google Sheets API"""
# #     if not GSHEETS_AVAILABLE:
# #         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
# #         return None
    
# #     try:
# #         if os.path.exists("service_account.json"):
# #             credentials = Credentials.from_service_account_file(
# #                 "service_account.json",
# #                 scopes=[
# #                     'https://www.googleapis.com/auth/spreadsheets',
# #                     'https://www.googleapis.com/auth/drive'
# #                 ]
# #             )
# #             log.info("[OK] Authenticated with Google service account")
# #             return gspread.authorize(credentials)
# #         else:
# #             log.error("[ERROR] service_account.json not found in current folder")
# #             return None
# #     except Exception as e:
# #         log.error(f"[ERROR] Google Sheets auth failed: {e}")
# #         return None

# # def read_contacts_from_sheet(gc):
# #     """Read contacts from Google Sheet"""
# #     try:
# #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
        
# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet = spreadsheet.worksheet(SHEET_TAB)
        
# #         all_values = worksheet.get_all_values()
        
# #         if not all_values or len(all_values) < 3:
# #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# #             return []
        
# #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
        
# #         # Headers are in row 3 (index 2)
# #         headers = all_values[2]
# #         log.info(f"[INFO] Columns found: {headers}")
        
# #         contacts = []
        
# #         try:
# #             job_role_idx = headers.index("Job Role")
# #             company_idx = headers.index("Company")
# #             priority_idx = headers.index("Priority")
# #             name_idx = headers.index("Name")
# #             title_idx = headers.index("Title / Role")
# #             email_idx = headers.index("Contact Email")
# #             outreach_idx = headers.index("Outreach Email (Agent)")
# #             sent_idx = headers.index("Sent") if "Sent" in headers else -1
# #         except ValueError as e:
# #             log.error(f"[ERROR] Required column not found: {e}")
# #             log.error(f"[ERROR] Available columns: {headers}")
# #             return []
        
# #         # Start from row 4 (index 3) since headers are in row 3
# #         for row_idx, row in enumerate(all_values[3:], start=4):
# #             try:
# #                 if len(row) < max(email_idx, outreach_idx) + 1:
# #                     continue
                
# #                 email = row[email_idx].strip() if email_idx < len(row) else ""
                
# #                 if not email or "@" not in email:
# #                     continue
                
# #                 if sent_idx >= 0 and sent_idx < len(row):
# #                     sent_status = row[sent_idx].strip().lower()
# #                     if sent_status in ("yes", "true", "sent", "[sent]"):
# #                         continue
                
# #                 contact = {
# #                     "row_number": row_idx,
# #                     "job_role": row[job_role_idx].strip() if job_role_idx < len(row) else "",
# #                     "company": row[company_idx].strip() if company_idx < len(row) else "",
# #                     "priority": row[priority_idx].strip() if priority_idx < len(row) else "",
# #                     "name": row[name_idx].strip() if name_idx < len(row) else "",
# #                     "title": row[title_idx].strip() if title_idx < len(row) else "",
# #                     "email": email,
# #                     "outreach_email": row[outreach_idx].strip() if outreach_idx < len(row) else ""
# #                 }
                
# #                 contacts.append(contact)
# #             except Exception as e:
# #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# #                 continue
        
# #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send")
# #         return contacts
        
# #     except Exception as e:
# #         log.error(f"[ERROR] Failed to read sheet: {e}")
# #         import traceback
# #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# #         return []

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # EMAIL PERSONALIZATION
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def personalize_email(subject, body, contact, sender):
# #     """Replace placeholders"""
    
# #     subject = subject.replace("[Hiring Manager's Name]", contact["name"])
# #     subject = subject.replace("[Your Name]", sender["name"])
# #     subject = subject.replace("[Your Position]", "Consultant")
# #     subject = subject.replace("[Company]", contact["company"])
    
# #     body = body.replace("[Hiring Manager's Name]", contact["name"])
# #     body = body.replace("[Your Name]", sender["name"])
# #     body = body.replace("[Your Position]", "Consultant")
# #     body = body.replace("[Company]", contact["company"])
    
# #     return subject, body

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # SMTP - WITH CC SUPPORT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# #     """Send email with CC support"""
# #     try:
# #         msg = MIMEMultipart()
# #         msg["From"] = f"{sender['name']} <{sender['email']}>"
# #         msg["To"] = recipient_email
# #         msg["Subject"] = subject
        
# #         # ADD CC HEADER
# #         if cc_email:
# #             msg["Cc"] = cc_email
        
# #         if reply_to:
# #             msg["Reply-To"] = reply_to
        
# #         msg.attach(MIMEText(body, "html"))
        
# #         # IMPORTANT: When sending with CC, include CC email in recipient list
# #         recipients = [recipient_email]
# #         if cc_email:
# #             recipients.append(cc_email)
        
# #         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
# #             server.starttls()
# #             server.login(sender["email"], sender["password"])
# #             # Send to both recipient and CC
# #             server.send_message(msg)
        
# #         return True, None
        
# #     except Exception as e:
# #         return False, str(e)

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MONGODB
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def get_mongodb():
# #     """Connect to MongoDB"""
# #     if not MONGODB_AVAILABLE:
# #         return None
    
# #     try:
# #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# #         client.admin.command("ping")
# #         db = client[MONGO_DB]
# #         return db
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# #         return None

# # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# #     """Log to MongoDB - WITH CC INFO"""
# #     if db is None:
# #         return
    
# #     try:
# #         doc = {
# #             "timestamp": datetime.now(timezone.utc),
# #             "contact_name": contact["name"],
# #             "contact_email": contact["email"],
# #             "company": contact["company"],
# #             "sender_name": sender["name"],
# #             "sender_email": sender["email"],
# #             "cc_email": cc_email,
# #             "subject": subject[:100],
# #             "status": "sent" if success else "failed",
# #             "error": error,
# #             "sheet_row": contact["row_number"]
# #         }
        
# #         db.google_sheet_emails.insert_one(doc)
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MARK SENT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def mark_sent_in_sheet(worksheet, row_number, success):
# #     """Mark as sent in sheet"""
# #     try:
# #         headers = worksheet.row_values(3)  # Headers in row 3
# #         if "Sent" in headers:
# #             sent_col = headers.index("Sent") + 1
# #             status = "[SENT]" if success else "[FAILED]"
# #             worksheet.update_cell(row_number, sent_col, status)
# #     except Exception as e:
# #         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MAIN
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def main():
# #     log.info("\n" + "="*70)
# #     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH CC")
# #     log.info("="*70 + "\n")
    
# #     # Authenticate
# #     gc = authenticate_google_sheets()
# #     if gc is None:
# #         log.error("[ERROR] Cannot proceed without Google Sheets")
# #         return
    
# #     # MongoDB
# #     db = get_mongodb()
# #     if db is not None:
# #         log.info("[OK] MongoDB connected")
# #     else:
# #         log.warning("[WARNING] MongoDB unavailable")
    
# #     # Read contacts
# #     contacts = read_contacts_from_sheet(gc)
# #     if not contacts:
# #         log.error("[ERROR] No contacts to send")
# #         return
    
# #     # Get worksheet
# #     try:
# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# #     except Exception as e:
# #         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
# #         worksheet = None
    
# #     # Stats
# #     log.info("\n" + "="*70)
# #     log.info("[STATS] SENDING CONFIGURATION")
# #     log.info("="*70)
# #     log.info(f"Total contacts: {len(contacts)}")
# #     log.info(f"Batch size: {BATCH_SIZE} email(s)")
# #     log.info(f"Batch interval: {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# #     log.info(f"CC email: {CC_EMAIL}")
# #     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
# #     log.info(f"Estimated time: {total_hours:.1f} hours ({total_hours/24:.1f} days)")
# #     log.info("="*70 + "\n")
    
# #     # Send emails
# #     sender_index = 0
# #     sent_count = 0
# #     failed_count = 0
    
# #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# #         batch = contacts[batch_start:batch_start + BATCH_SIZE]
        
# #         for contact in batch:
# #             try:
# #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# #                 sender_index += 1
                
# #                 subject = contact["outreach_email"].split("\n")[0] if contact["outreach_email"] else "Security Opportunity"
# #                 body = contact["outreach_email"]
                
# #                 subject, body = personalize_email(subject, body, contact, sender)
                
# #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# #                 log.info(f"        From: {sender['name']}")
# #                 log.info(f"        Company: {contact['company']}")
# #                 log.info(f"        CC: {CC_EMAIL}")
                
# #                 # Send with CC
# #                 success, error = send_email(
# #                     sender,
# #                     contact["email"],
# #                     subject,
# #                     body,
# #                     sender["reply_to"],
# #                     cc_email=CC_EMAIL
# #                 )
                
# #                 if success:
# #                     log.info(f"        Status: [OK] SENT")
# #                     sent_count += 1
                    
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# #                 else:
# #                     log.error(f"        Status: [FAILED] {error[:60]}")
# #                     failed_count += 1
                    
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)
                
# #                 # Log with CC info
# #                 if db is not None:
# #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=CC_EMAIL)
                
# #             except Exception as e:
# #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# #                 failed_count += 1
        
# #         # Wait
# #         if batch_start + BATCH_SIZE < len(contacts):
# #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
# #             time.sleep(BATCH_INTERVAL_SECONDS)
    
# #     # Summary
# #     log.info("\n" + "="*70)
# #     log.info("[COMPLETE] ALL EMAILS PROCESSED")
# #     log.info("="*70)
# #     log.info(f"[RESULT] Sent: {sent_count}")
# #     log.info(f"[RESULT] Failed: {failed_count}")
# #     log.info(f"[RESULT] Total: {sent_count + failed_count}")
# #     log.info(f"[RESULT] CC'd to: {CC_EMAIL}")
# #     if sent_count + failed_count > 0:
# #         rate = (sent_count / (sent_count + failed_count)) * 100
# #         log.info(f"[RESULT] Success Rate: {rate:.1f}%")
# #     log.info("="*70 + "\n")

# # if __name__ == "__main__":
# #     main()


























# # #!/usr/bin/env python
# # # -*- coding: utf-8 -*-
# # # ═══════════════════════════════════════════════════════════════════════════════
# # # google_sheet_email_sender.py - WITH AUTOMATIC EMAIL FORMATTING
# # # ═══════════════════════════════════════════════════════════════════════════════

# # import os
# # import sys
# # import time
# # import smtplib
# # import logging
# # import re
# # from datetime import datetime, timezone
# # from email.mime.text import MIMEText
# # from email.mime.multipart import MIMEMultipart
# # from dotenv import load_dotenv

# # load_dotenv()

# # # Handle Unicode on Windows
# # if sys.platform == 'win32':
# #     import io
# #     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# # try:
# #     from pymongo import MongoClient
# #     MONGODB_AVAILABLE = True
# # except ImportError:
# #     MONGODB_AVAILABLE = False

# # try:
# #     from google.oauth2.service_account import Credentials
# #     import gspread
# #     GSHEETS_AVAILABLE = True
# # except ImportError:
# #     GSHEETS_AVAILABLE = False

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # CONFIGURATION
# # # ═══════════════════════════════════════════════════════════════════════════════

# # GOOGLE_SHEET_NAME = "linkedin_msg"
# # SHEET_TAB = "master_contacts"

# # # CC EMAIL - ALL EMAILS WILL BE CC'D TO THIS ADDRESS
# # CC_EMAIL = "neha02.sitl@gmail.com"

# # MONGO_URI = os.getenv("MONGO_URI")
# # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # SMTP_SERVER = "mail.secureitlab.org"
# # SMTP_PORT = 587

# # BATCH_SIZE = 1
# # BATCH_INTERVAL_SECONDS = 300

# # SENDER_ACCOUNTS = [
# #     {
# #         "name": "Ashish",
# #         "email": "ashish@secureitlab.org",
# #         "reply_to": "ashish@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_1")
# #     },
# #     {
# #         "name": "Yash",
# #         "email": "yash.rohatgi@secureitlab.org",
# #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_2")
# #     },
# #     {
# #         "name": "Abdu",
# #         "email": "abdu.nafih@secureitlab.org",
# #         "reply_to": "abdu.nafih@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_3")
# #     },
# #     {
# #         "name": "Subeer",
# #         "email": "subeer@secureitlab.org",
# #         "reply_to": "subeer@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_4")
# #     },
# # ]

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # LOGGING
# # # ═══════════════════════════════════════════════════════════════════════════════

# # logging.basicConfig(
# #     level=logging.INFO,
# #     format='%(asctime)s | %(levelname)s | %(message)s',
# #     handlers=[
# #         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
# #         logging.StreamHandler(sys.stdout)
# #     ]
# # )
# # log = logging.getLogger(__name__)

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # EMAIL FORMATTING - AUTOMATIC CLEANUP
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def format_email_body(raw_body):
# #     """
# #     Automatically format email body for professional presentation
# #     Removes Subject line, adds proper formatting, converts to HTML
# #     """
    
# #     # Step 1: Remove "Subject: ..." line from beginning
# #     lines = raw_body.split('\n')
# #     body_lines = []
    
# #     for line in lines:
# #         # Skip lines that start with "Subject:"
# #         if line.strip().lower().startswith('subject:'):
# #             continue
# #         body_lines.append(line)
    
# #     # Join back together
# #     body = '\n'.join(body_lines).strip()
    
# #     # Step 2: Clean up multiple spaces
# #     body = re.sub(r'\n\s*\n', '\n\n', body)  # Fix multiple blank lines
# #     body = re.sub(r'  +', ' ', body)  # Fix multiple spaces
    
# #     # Step 3: Split into paragraphs
# #     paragraphs = body.split('\n\n')
    
# #     # Step 4: Convert to HTML with proper formatting
# #     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
    
# #     for para in paragraphs:
# #         para = para.strip()
# #         if para:
# #             # Add paragraph with spacing
# #             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'
    
# #     html_body += '</body></html>'
    
# #     return html_body

# # def extract_subject(raw_body):
# #     """
# #     Extract subject from email body if it starts with "Subject:"
# #     Otherwise return None (subject will be set separately)
# #     """
# #     lines = raw_body.split('\n')
    
# #     for line in lines:
# #         if line.strip().lower().startswith('subject:'):
# #             # Extract subject after "Subject: "
# #             subject = line.split(':', 1)[1].strip()
# #             return subject
    
# #     return None

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # GOOGLE SHEETS
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def authenticate_google_sheets():
# #     """Authenticate with Google Sheets API"""
# #     if not GSHEETS_AVAILABLE:
# #         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
# #         return None
    
# #     try:
# #         if os.path.exists("service_account.json"):
# #             credentials = Credentials.from_service_account_file(
# #                 "service_account.json",
# #                 scopes=[
# #                     'https://www.googleapis.com/auth/spreadsheets',
# #                     'https://www.googleapis.com/auth/drive'
# #                 ]
# #             )
# #             log.info("[OK] Authenticated with Google service account")
# #             return gspread.authorize(credentials)
# #         else:
# #             log.error("[ERROR] service_account.json not found in current folder")
# #             return None
# #     except Exception as e:
# #         log.error(f"[ERROR] Google Sheets auth failed: {e}")
# #         return None

# # def read_contacts_from_sheet(gc):
# #     """Read contacts from Google Sheet"""
# #     try:
# #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
        
# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet = spreadsheet.worksheet(SHEET_TAB)
        
# #         all_values = worksheet.get_all_values()
        
# #         if not all_values or len(all_values) < 3:
# #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# #             return []
        
# #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
        
# #         # Headers are in row 3 (index 2)
# #         headers = all_values[2]
# #         log.info(f"[INFO] Columns found: {headers}")
        
# #         contacts = []
        
# #         try:
# #             job_role_idx = headers.index("Job Role")
# #             company_idx = headers.index("Company")
# #             priority_idx = headers.index("Priority")
# #             name_idx = headers.index("Name")
# #             title_idx = headers.index("Title / Role")
# #             email_idx = headers.index("Contact Email")
# #             outreach_idx = headers.index("Outreach Email (Agent)")
# #             sent_idx = headers.index("Sent") if "Sent" in headers else -1
# #         except ValueError as e:
# #             log.error(f"[ERROR] Required column not found: {e}")
# #             log.error(f"[ERROR] Available columns: {headers}")
# #             return []
        
# #         # Start from row 4 (index 3) since headers are in row 3
# #         for row_idx, row in enumerate(all_values[3:], start=4):
# #             try:
# #                 if len(row) < max(email_idx, outreach_idx) + 1:
# #                     continue
                
# #                 email = row[email_idx].strip() if email_idx < len(row) else ""
                
# #                 if not email or "@" not in email:
# #                     continue
                
# #                 if sent_idx >= 0 and sent_idx < len(row):
# #                     sent_status = row[sent_idx].strip().lower()
# #                     if sent_status in ("yes", "true", "sent", "[sent]"):
# #                         continue
                
# #                 contact = {
# #                     "row_number": row_idx,
# #                     "job_role": row[job_role_idx].strip() if job_role_idx < len(row) else "",
# #                     "company": row[company_idx].strip() if company_idx < len(row) else "",
# #                     "priority": row[priority_idx].strip() if priority_idx < len(row) else "",
# #                     "name": row[name_idx].strip() if name_idx < len(row) else "",
# #                     "title": row[title_idx].strip() if title_idx < len(row) else "",
# #                     "email": email,
# #                     "outreach_email": row[outreach_idx].strip() if outreach_idx < len(row) else ""
# #                 }
                
# #                 contacts.append(contact)
# #             except Exception as e:
# #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# #                 continue
        
# #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send")
# #         return contacts
        
# #     except Exception as e:
# #         log.error(f"[ERROR] Failed to read sheet: {e}")
# #         import traceback
# #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# #         return []

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # EMAIL PERSONALIZATION
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def personalize_email(subject, body, contact, sender):
# #     """Replace placeholders"""
    
# #     subject = subject.replace("[Hiring Manager's Name]", contact["name"])
# #     subject = subject.replace("[Your Name]", sender["name"])
# #     subject = subject.replace("[Your Position]", "Consultant")
# #     subject = subject.replace("[Company]", contact["company"])
    
# #     body = body.replace("[Hiring Manager's Name]", contact["name"])
# #     body = body.replace("[Your Name]", sender["name"])
# #     body = body.replace("[Your Position]", "Consultant")
# #     body = body.replace("[Company]", contact["company"])
    
# #     return subject, body

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # SMTP - WITH CC AND FORMATTING
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# #     """Send email with CC support and HTML formatting"""
# #     try:
# #         msg = MIMEMultipart('alternative')
# #         msg["From"] = f"{sender['name']} <{sender['email']}>"
# #         msg["To"] = recipient_email
# #         msg["Subject"] = subject
        
# #         # ADD CC HEADER
# #         if cc_email:
# #             msg["Cc"] = cc_email
        
# #         if reply_to:
# #             msg["Reply-To"] = reply_to
        
# #         # Format body as HTML
# #         html_body = format_email_body(body)
        
# #         # Attach HTML body
# #         msg.attach(MIMEText(html_body, 'html'))
        
# #         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
# #             server.starttls()
# #             server.login(sender["email"], sender["password"])
# #             server.send_message(msg)
        
# #         return True, None
        
# #     except Exception as e:
# #         return False, str(e)

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MONGODB
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def get_mongodb():
# #     """Connect to MongoDB"""
# #     if not MONGODB_AVAILABLE:
# #         return None
    
# #     try:
# #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# #         client.admin.command("ping")
# #         db = client[MONGO_DB]
# #         return db
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# #         return None

# # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# #     """Log to MongoDB - WITH CC INFO"""
# #     if db is None:
# #         return
    
# #     try:
# #         doc = {
# #             "timestamp": datetime.now(timezone.utc),
# #             "contact_name": contact["name"],
# #             "contact_email": contact["email"],
# #             "company": contact["company"],
# #             "sender_name": sender["name"],
# #             "sender_email": sender["email"],
# #             "cc_email": cc_email,
# #             "subject": subject[:100],
# #             "status": "sent" if success else "failed",
# #             "error": error,
# #             "sheet_row": contact["row_number"]
# #         }
        
# #         db.google_sheet_emails.insert_one(doc)
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MARK SENT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def mark_sent_in_sheet(worksheet, row_number, success):
# #     """Mark as sent in sheet"""
# #     try:
# #         headers = worksheet.row_values(3)  # Headers in row 3
# #         if "Sent" in headers:
# #             sent_col = headers.index("Sent") + 1
# #             status = "[SENT]" if success else "[FAILED]"
# #             worksheet.update_cell(row_number, sent_col, status)
# #     except Exception as e:
# #         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MAIN
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def main():
# #     log.info("\n" + "="*70)
# #     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH AUTO FORMATTING")
# #     log.info("="*70 + "\n")
    
# #     # Authenticate
# #     gc = authenticate_google_sheets()
# #     if gc is None:
# #         log.error("[ERROR] Cannot proceed without Google Sheets")
# #         return
    
# #     # MongoDB
# #     db = get_mongodb()
# #     if db is not None:
# #         log.info("[OK] MongoDB connected")
# #     else:
# #         log.warning("[WARNING] MongoDB unavailable")
    
# #     # Read contacts
# #     contacts = read_contacts_from_sheet(gc)
# #     if not contacts:
# #         log.error("[ERROR] No contacts to send")
# #         return
    
# #     # Get worksheet
# #     try:
# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# #     except Exception as e:
# #         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
# #         worksheet = None
    
# #     # Stats
# #     log.info("\n" + "="*70)
# #     log.info("[STATS] SENDING CONFIGURATION")
# #     log.info("="*70)
# #     log.info(f"Total contacts: {len(contacts)}")
# #     log.info(f"Batch size: {BATCH_SIZE} email(s)")
# #     log.info(f"Batch interval: {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# #     log.info(f"CC email: {CC_EMAIL}")
# #     log.info(f"Email formatting: AUTOMATIC (removes Subject line, adds HTML formatting)")
# #     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
# #     log.info(f"Estimated time: {total_hours:.1f} hours ({total_hours/24:.1f} days)")
# #     log.info("="*70 + "\n")
    
# #     # Send emails
# #     sender_index = 0
# #     sent_count = 0
# #     failed_count = 0
    
# #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# #         batch = contacts[batch_start:batch_start + BATCH_SIZE]
        
# #         for contact in batch:
# #             try:
# #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# #                 sender_index += 1
                
# #                 raw_body = contact["outreach_email"]
                
# #                 # Extract subject from body if it exists
# #                 extracted_subject = extract_subject(raw_body)
# #                 if extracted_subject:
# #                     subject = extracted_subject
# #                 else:
# #                     # Use first line as subject
# #                     subject = raw_body.split("\n")[0] if raw_body else "Security Opportunity"
                
# #                 # Personalize
# #                 subject, body = personalize_email(subject, raw_body, contact, sender)
                
# #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# #                 log.info(f"        From: {sender['name']}")
# #                 log.info(f"        Company: {contact['company']}")
# #                 log.info(f"        CC: {CC_EMAIL}")
# #                 log.info(f"        Subject: {subject[:50]}...")
                
# #                 # Send with CC and auto-formatting
# #                 success, error = send_email(
# #                     sender,
# #                     contact["email"],
# #                     subject,
# #                     body,
# #                     sender["reply_to"],
# #                     cc_email=CC_EMAIL
# #                 )
                
# #                 if success:
# #                     log.info(f"        Status: [OK] SENT")
# #                     sent_count += 1
                    
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# #                 else:
# #                     log.error(f"        Status: [FAILED] {error[:60]}")
# #                     failed_count += 1
                    
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)
                
# #                 # Log with CC info
# #                 if db is not None:
# #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=CC_EMAIL)
                
# #             except Exception as e:
# #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# #                 failed_count += 1
        
# #         # Wait
# #         if batch_start + BATCH_SIZE < len(contacts):
# #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
# #             time.sleep(BATCH_INTERVAL_SECONDS)
    
# #     # Summary
# #     log.info("\n" + "="*70)
# #     log.info("[COMPLETE] ALL EMAILS PROCESSED")
# #     log.info("="*70)
# #     log.info(f"[RESULT] Sent: {sent_count}")
# #     log.info(f"[RESULT] Failed: {failed_count}")
# #     log.info(f"[RESULT] Total: {sent_count + failed_count}")
# #     log.info(f"[RESULT] CC'd to: {CC_EMAIL}")
# #     log.info(f"[RESULT] Format: HTML with proper spacing")
# #     if sent_count + failed_count > 0:
# #         rate = (sent_count / (sent_count + failed_count)) * 100
# #         log.info(f"[RESULT] Success Rate: {rate:.1f}%")
# #     log.info("="*70 + "\n")

# # if __name__ == "__main__":
# #     main()



































# #!/usr/bin/env python
# # -*- coding: utf-8 -*-
# # ═══════════════════════════════════════════════════════════════════════════════
# # google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
# # ═══════════════════════════════════════════════════════════════════════════════

# import os
# import sys
# import time
# import smtplib
# import logging
# import re
# from datetime import datetime, timezone
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from dotenv import load_dotenv

# load_dotenv()

# # Handle Unicode on Windows
# if sys.platform == 'win32':
#     import io
#     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# try:
#     from pymongo import MongoClient
#     MONGODB_AVAILABLE = True
# except ImportError:
#     MONGODB_AVAILABLE = False

# try:
#     from google.oauth2.service_account import Credentials
#     import gspread
#     GSHEETS_AVAILABLE = True
# except ImportError:
#     GSHEETS_AVAILABLE = False

# # ═══════════════════════════════════════════════════════════════════════════════
# # CONFIGURATION
# # ═══════════════════════════════════════════════════════════════════════════════

# GOOGLE_SHEET_NAME = "linkedin_msg"
# SHEET_TAB = "master_contacts"

# MONGO_URI = os.getenv("MONGO_URI")
# MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# SMTP_SERVER = "mail.secureitlab.org"
# SMTP_PORT = 587

# BATCH_SIZE = 1
# BATCH_INTERVAL_SECONDS = 300

# # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# SENDER_ACCOUNTS = [
#     {
#         "name": "Ashish Sharma",
#         "email": "ashish@secureitlab.org",
#         "reply_to": "ashish@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_1"),
#         "cc_email": "ashish@secureitlabservices.com"  # Ashish's CC
#     },
#     {
#         "name": "Yash Rohatgi",
#         "email": "yash.rohatgi@secureitlab.org",
#         "reply_to": "yash.rohatgi@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_2"),
#         "cc_email": "yash.rohatgi@secureitlabservices.com"  # Yash's CC
#     },
#     {
#         "name": "Abdu Nafih",
#         "email": "abdu.nafih@secureitlab.org",
#         "reply_to": "abdu.nafih@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_3"),
#         "cc_email": "abdu.nafih@secureitlabservices.com"  # Abdu's CC
#     },
#     {
#         "name": "Subeer",
#         "email": "subeer@secureitlab.org",
#         "reply_to": "subeer@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_4"),
#         "cc_email": "subeer@secureitlabservices.com"  # Subeer's CC
#     },
# ]

# # ═══════════════════════════════════════════════════════════════════════════════
# # LOGGING
# # ═══════════════════════════════════════════════════════════════════════════════

# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s | %(levelname)s | %(message)s',
#     handlers=[
#         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
#         logging.StreamHandler(sys.stdout)
#     ]
# )
# log = logging.getLogger(__name__)

# # ═══════════════════════════════════════════════════════════════════════════════
# # EMAIL FORMATTING - AUTOMATIC CLEANUP
# # ═══════════════════════════════════════════════════════════════════════════════

# def format_email_body(raw_body):
#     """
#     Automatically format email body for professional presentation
#     Removes Subject line, adds proper formatting, converts to HTML
#     """
    
#     # Step 1: Remove "Subject: ..." line from beginning
#     lines = raw_body.split('\n')
#     body_lines = []
    
#     for line in lines:
#         # Skip lines that start with "Subject:"
#         if line.strip().lower().startswith('subject:'):
#             continue
#         body_lines.append(line)
    
#     # Join back together
#     body = '\n'.join(body_lines).strip()
    
#     # Step 2: Clean up multiple spaces
#     body = re.sub(r'\n\s*\n', '\n\n', body)  # Fix multiple blank lines
#     body = re.sub(r'  +', ' ', body)  # Fix multiple spaces
    
#     # Step 3: Split into paragraphs
#     paragraphs = body.split('\n\n')
    
#     # Step 4: Convert to HTML with proper formatting
#     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'
    
#     for para in paragraphs:
#         para = para.strip()
#         if para:
#             # Add paragraph with spacing
#             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'
    
#     html_body += '</body></html>'
    
#     return html_body

# def extract_subject(raw_body):
#     """
#     Extract subject from email body if it starts with "Subject:"
#     Otherwise return None (subject will be set separately)
#     """
#     lines = raw_body.split('\n')
    
#     for line in lines:
#         if line.strip().lower().startswith('subject:'):
#             # Extract subject after "Subject: "
#             subject = line.split(':', 1)[1].strip()
#             return subject
    
#     return None

# # ═══════════════════════════════════════════════════════════════════════════════
# # GOOGLE SHEETS
# # ═══════════════════════════════════════════════════════════════════════════════

# def authenticate_google_sheets():
#     """Authenticate with Google Sheets API"""
#     if not GSHEETS_AVAILABLE:
#         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
#         return None
    
#     try:
#         if os.path.exists("service_account.json"):
#             credentials = Credentials.from_service_account_file(
#                 "service_account.json",
#                 scopes=[
#                     'https://www.googleapis.com/auth/spreadsheets',
#                     'https://www.googleapis.com/auth/drive'
#                 ]
#             )
#             log.info("[OK] Authenticated with Google service account")
#             return gspread.authorize(credentials)
#         else:
#             log.error("[ERROR] service_account.json not found in current folder")
#             return None
#     except Exception as e:
#         log.error(f"[ERROR] Google Sheets auth failed: {e}")
#         return None

# def read_contacts_from_sheet(gc):
#     """Read contacts from Google Sheet"""
#     try:
#         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
#         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
        
#         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
#         worksheet = spreadsheet.worksheet(SHEET_TAB)
        
#         all_values = worksheet.get_all_values()
        
#         if not all_values or len(all_values) < 3:
#             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
#             return []
        
#         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
        
#         # Headers are in row 3 (index 2)
#         headers = all_values[2]
#         log.info(f"[INFO] Columns found: {headers}")
        
#         contacts = []
        
#         try:
#             job_role_idx = headers.index("Job Role")
#             company_idx = headers.index("Company")
#             priority_idx = headers.index("Priority")
#             name_idx = headers.index("Name")
#             title_idx = headers.index("Title / Role")
#             email_idx = headers.index("Contact Email")
#             outreach_idx = headers.index("Outreach Email (Agent)")
#             sent_idx = headers.index("Sent") if "Sent" in headers else -1
#         except ValueError as e:
#             log.error(f"[ERROR] Required column not found: {e}")
#             log.error(f"[ERROR] Available columns: {headers}")
#             return []
        
#         # Start from row 4 (index 3) since headers are in row 3
#         for row_idx, row in enumerate(all_values[3:], start=4):
#             try:
#                 if len(row) < max(email_idx, outreach_idx) + 1:
#                     continue
                
#                 email = row[email_idx].strip() if email_idx < len(row) else ""
                
#                 if not email or "@" not in email:
#                     continue
                
#                 if sent_idx >= 0 and sent_idx < len(row):
#                     sent_status = row[sent_idx].strip().lower()
#                     if sent_status in ("yes", "true", "sent", "[sent]"):
#                         continue
                
#                 contact = {
#                     "row_number": row_idx,
#                     "job_role": row[job_role_idx].strip() if job_role_idx < len(row) else "",
#                     "company": row[company_idx].strip() if company_idx < len(row) else "",
#                     "priority": row[priority_idx].strip() if priority_idx < len(row) else "",
#                     "name": row[name_idx].strip() if name_idx < len(row) else "",
#                     "title": row[title_idx].strip() if title_idx < len(row) else "",
#                     "email": email,
#                     "outreach_email": row[outreach_idx].strip() if outreach_idx < len(row) else ""
#                 }
                
#                 contacts.append(contact)
#             except Exception as e:
#                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
#                 continue
        
#         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send")
#         return contacts
        
#     except Exception as e:
#         log.error(f"[ERROR] Failed to read sheet: {e}")
#         import traceback
#         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
#         return []

# # ═══════════════════════════════════════════════════════════════════════════════
# # EMAIL PERSONALIZATION
# # ═══════════════════════════════════════════════════════════════════════════════

# def personalize_email(subject, body, contact, sender):
#     """Replace placeholders"""
    
#     subject = subject.replace("[Hiring Manager's Name]", contact["name"])
#     subject = subject.replace("[Your Name]", sender["name"])
#     subject = subject.replace("[Your Position]", "Consultant")
#     subject = subject.replace("[Company]", contact["company"])
    
#     body = body.replace("[Hiring Manager's Name]", contact["name"])
#     body = body.replace("[Your Name]", sender["name"])
#     body = body.replace("[Your Position]", "Consultant")
#     body = body.replace("[Company]", contact["company"])
    
#     return subject, body

# # ═══════════════════════════════════════════════════════════════════════════════
# # SMTP - WITH CC AND FORMATTING
# # ═══════════════════════════════════════════════════════════════════════════════

# def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
#     """Send email with CC support and HTML formatting"""
#     try:
#         msg = MIMEMultipart('alternative')
#         msg["From"] = f"{sender['name']} <{sender['email']}>"
#         msg["To"] = recipient_email
#         msg["Subject"] = subject
        
#         # ADD CC HEADER
#         if cc_email:
#             msg["Cc"] = cc_email
        
#         if reply_to:
#             msg["Reply-To"] = reply_to
        
#         # Format body as HTML
        
#         html_body = format_email_body(body)
        
#         # Attach HTML body
#         msg.attach(MIMEText(html_body, 'html'))
        
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
#             server.starttls()
#             server.login(sender["email"], sender["password"])
#             server.send_message(msg)
        
#         return True, None
        
#     except Exception as e:
#         return False, str(e)

# # ═══════════════════════════════════════════════════════════════════════════════
# # MONGODB
# # ═══════════════════════════════════════════════════════════════════════════════

# def get_mongodb():
#     """Connect to MongoDB"""
#     if not MONGODB_AVAILABLE:
#         return None
    
#     try:
#         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
#         client.admin.command("ping")
#         db = client[MONGO_DB]
#         return db
#     except Exception as e:
#         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
#         return None

# def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
#     """Log to MongoDB - WITH CC INFO"""
#     if db is None:
#         return
    
#     try:
#         doc = {
#             "timestamp": datetime.now(timezone.utc),
#             "contact_name": contact["name"],
#             "contact_email": contact["email"],
#             "company": contact["company"],
#             "sender_name": sender["name"],
#             "sender_email": sender["email"],
#             "cc_email": cc_email,
#             "subject": subject[:100],
#             "status": "sent" if success else "failed",
#             "error": error,
#             "sheet_row": contact["row_number"]
#         }
        
#         db.google_sheet_emails.insert_one(doc)
#     except Exception as e:
#         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # ═══════════════════════════════════════════════════════════════════════════════
# # MARK SENT
# # ═══════════════════════════════════════════════════════════════════════════════

# def mark_sent_in_sheet(worksheet, row_number, success):
#     """Mark as sent in sheet"""
#     try:
#         headers = worksheet.row_values(3)  # Headers in row 3
#         if "Sent" in headers:
#             sent_col = headers.index("Sent") + 1
#             status = "[SENT]" if success else "[FAILED]"
#             worksheet.update_cell(row_number, sent_col, status)
#     except Exception as e:
#         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # ═══════════════════════════════════════════════════════════════════════════════
# # MAIN
# # ═══════════════════════════════════════════════════════════════════════════════

# def main():
#     log.info("\n" + "="*70)
#     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH INDIVIDUAL CC EMAILS")
#     log.info("="*70 + "\n")
    
#     # Authenticate
#     gc = authenticate_google_sheets()
#     if gc is None:
#         log.error("[ERROR] Cannot proceed without Google Sheets")
#         return
    
#     # MongoDB
#     db = get_mongodb()
#     if db is not None:
#         log.info("[OK] MongoDB connected")
#     else:
#         log.warning("[WARNING] MongoDB unavailable")
    
#     # Read contacts
#     contacts = read_contacts_from_sheet(gc)
#     if not contacts:
#         log.error("[ERROR] No contacts to send")
#         return
    
#     # Get worksheet
#     try:
#         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
#         worksheet = spreadsheet.worksheet(SHEET_TAB)
#     except Exception as e:
#         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
#         worksheet = None
    
#     # Stats
#     log.info("\n" + "="*70)
#     log.info("[STATS] SENDING CONFIGURATION")
#     log.info("="*70)
#     log.info(f"Total contacts: {len(contacts)}")
#     log.info(f"Batch size: {BATCH_SIZE} email(s)")
#     log.info(f"Batch interval: {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
#     log.info(f"\nCC EMAILS BY SENDER:")
#     for sender in SENDER_ACCOUNTS:
#         log.info(f"  {sender['name']:12} → {sender['cc_email']}")
#     log.info(f"\nEmail formatting: AUTOMATIC (removes Subject line, adds HTML formatting)")
#     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
#     log.info(f"Estimated time: {total_hours:.1f} hours ({total_hours/24:.1f} days)")
#     log.info("="*70 + "\n")
    
#     # Send emails
#     sender_index = 0
#     sent_count = 0
#     failed_count = 0
    
#     for batch_start in range(0, len(contacts), BATCH_SIZE):
#         batch = contacts[batch_start:batch_start + BATCH_SIZE]
        
#         for contact in batch:
#             try:
#                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
#                 sender_index += 1
                
#                 raw_body = contact["outreach_email"]
                
#                 # Extract subject from body if it exists
#                 extracted_subject = extract_subject(raw_body)
#                 if extracted_subject:
#                     subject = extracted_subject
#                 else:
#                     # Use first line as subject
#                     subject = raw_body.split("\n")[0] if raw_body else "Security Opportunity"
                
#                 # Personalize
#                 subject, body = personalize_email(subject, raw_body, contact, sender)
                
#                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
#                 log.info(f"        From: {sender['name']}")
#                 log.info(f"        Company: {contact['company']}")
#                 log.info(f"        CC: {sender['cc_email']}")
#                 log.info(f"        Subject: {subject[:50]}...")
                
#                 # Send with CC and auto-formatting
#                 success, error = send_email(
#                     sender,
#                     contact["email"],
#                     subject,
#                     body,
#                     sender["reply_to"],
#                     cc_email=sender["cc_email"]  # Use sender's CC email
#                 )
                
#                 if success:
#                     log.info(f"        Status: [OK] SENT")
#                     sent_count += 1
                    
#                     if worksheet:
#                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
#                 else:
#                     log.error(f"        Status: [FAILED] {error[:60]}")
#                     failed_count += 1
                    
#                     if worksheet:
#                         mark_sent_in_sheet(worksheet, contact["row_number"], False)
                
#                 # Log with CC info
#                 if db is not None:
#                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])
                
#             except Exception as e:
#                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
#                 failed_count += 1
        
#         # Wait
#         if batch_start + BATCH_SIZE < len(contacts):
#             remaining = len(contacts) - (batch_start + BATCH_SIZE)
#             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
#             time.sleep(BATCH_INTERVAL_SECONDS)
    
#     # Summary
#     log.info("\n" + "="*70)
#     log.info("[COMPLETE] ALL EMAILS PROCESSED")
#     log.info("="*70)
#     log.info(f"[RESULT] Sent: {sent_count}")
#     log.info(f"[RESULT] Failed: {failed_count}")
#     log.info(f"[RESULT] Total: {sent_count + failed_count}")
#     log.info(f"[RESULT] Format: HTML with proper spacing")
#     log.info(f"\n[RESULT] CC SUMMARY:")
#     for sender in SENDER_ACCOUNTS:
#         log.info(f"  {sender['name']:12} emails CC'd to: {sender['cc_email']}")
#     if sent_count + failed_count > 0:
#         rate = (sent_count / (sent_count + failed_count)) * 100
#         log.info(f"\n[RESULT] Success Rate: {rate:.1f}%")
#     log.info("="*70 + "\n")

# if __name__ == "__main__":
#     main()



















#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════════
# google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
# ═══════════════════════════════════════════════════════════════════════════════

import os
import sys
import time
import smtplib
import logging
import re
from datetime import datetime, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

# Handle Unicode on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

try:
    from google.oauth2.service_account import Credentials
    import gspread
    GSHEETS_AVAILABLE = True
except ImportError:
    GSHEETS_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

GOOGLE_SHEET_NAME = "linkedin_msg"
SHEET_TAB = "master_contacts"

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

SMTP_SERVER = "mail.secureitlab.org"
SMTP_PORT = 587

BATCH_SIZE = 1
BATCH_INTERVAL_SECONDS = 300

# SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
SENDER_ACCOUNTS = [
    {
        "name": "Ashish Sharma",
        "email": "ashish.sharma@secureitlab.org",
        "reply_to": "ashish@secureitlabservices.com",
        "password": os.getenv("EMAIL_PASSWORD_1"),
        "cc_email": "ashish@secureitlabservices.com"
    },
    {
        "name": "Yash Rohatgi",
        "email": "yash@secureitlab.org",
        "reply_to": "yash.rohatgi@secureitlabservices.com",
        "password": os.getenv("EMAIL_PASSWORD_2"),
        "cc_email": "yash.rohatgi@secureitlabservices.com"
    },
    {
        "name": "Abdu Nafih",
        "email": "abdu.nafih@secureitlab.org",
        "reply_to": "abdu.nafih@secureitlabservices.com",
        "password": os.getenv("EMAIL_PASSWORD_3"),
        "cc_email": "abdu.nafih@secureitlabservices.com"
    },
    {
        "name": "Subeer",
        "email": "subeer@secureitlab.org",
        "reply_to": "subeer@secureitlabservices.com",
        "password": os.getenv("EMAIL_PASSWORD_4"),
        "cc_email": "subeer@secureitlabservices.com"
    },
]

# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
log = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# EMAIL FORMATTING - AUTOMATIC CLEANUP
# ═══════════════════════════════════════════════════════════════════════════════

def build_signature(sender):
    """
    Build a proper HTML signature block:
        <Sender Name>
        Consultant
        secureitlab.com | secureitlabservices.com
    Each item on its own line, no inline joining.
    """
    name = sender["name"]
    signature_html = (
        '<br>'
        '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
        f'<strong>{name}</strong><br>'
        'Consultant<br>'
        '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
        ' | '
        '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
        '</div>'
    )
    return signature_html


def format_email_body(raw_body, sender):
    """
    Automatically format email body for professional presentation.
    - Removes Subject line from body
    - Strips the plain-text sign-off lines that contain the sender name / Consultant
      (so they don't appear twice once the HTML signature is added)
    - Converts paragraphs to HTML
    - Appends a clean HTML signature
    """

    # Step 1: Remove "Subject: ..." line
    lines = raw_body.split('\n')
    body_lines = []
    for line in lines:
        if line.strip().lower().startswith('subject:'):
            continue
        body_lines.append(line)

    body = '\n'.join(body_lines).strip()

    # Step 2: Remove plain-text sign-off block that contains the sender name
    # This avoids "Best regards, \n Abdu Nafih \n Consultant" appearing before
    # the formatted signature.
    sender_name_lower = sender["name"].lower()
    sign_off_patterns = [
        r'(?i)(best regards?|kind regards?|regards?|sincerely|warm regards?)[,.]?\s*\n.*',
    ]
    for pat in sign_off_patterns:
        body = re.sub(pat, '', body, flags=re.DOTALL).strip()

    # Also strip any trailing line that is just the sender name or "Consultant ..."
    trailing_lines = body.split('\n')
    clean_trailing = []
    for line in trailing_lines:
        stripped = line.strip().lower()
        # Remove lines that are just the sender name, "consultant", or "consultant secureitlab*"
        if stripped == sender_name_lower:
            continue
        if re.match(r'^consultant\b', stripped):
            continue
        clean_trailing.append(line)
    body = '\n'.join(clean_trailing).strip()

    # Step 3: Clean up spacing
    body = re.sub(r'\n\s*\n', '\n\n', body)
    body = re.sub(r'  +', ' ', body)

    # Step 4: Convert to HTML paragraphs
    paragraphs = body.split('\n\n')
    html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

    for para in paragraphs:
        para = para.strip()
        if para:
            html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

    # Step 5: Append formatted signature
    html_body += build_signature(sender)
    html_body += '\n</body></html>'

    return html_body


def extract_subject(raw_body):
    """Extract subject from email body if it starts with 'Subject:'"""
    for line in raw_body.split('\n'):
        if line.strip().lower().startswith('subject:'):
            return line.split(':', 1)[1].strip()
    return None

# ═══════════════════════════════════════════════════════════════════════════════
# GOOGLE SHEETS
# ═══════════════════════════════════════════════════════════════════════════════

def authenticate_google_sheets():
    if not GSHEETS_AVAILABLE:
        log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
        return None
    try:
        if os.path.exists("service_account.json"):
            credentials = Credentials.from_service_account_file(
                "service_account.json",
                scopes=[
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
            )
            log.info("[OK] Authenticated with Google service account")
            return gspread.authorize(credentials)
        else:
            log.error("[ERROR] service_account.json not found in current folder")
            return None
    except Exception as e:
        log.error(f"[ERROR] Google Sheets auth failed: {e}")
        return None

def read_contacts_from_sheet(gc):
    try:
        log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
        log.info(f"[INFO] Opening tab: {SHEET_TAB}")

        spreadsheet = gc.open(GOOGLE_SHEET_NAME)
        worksheet = spreadsheet.worksheet(SHEET_TAB)
        all_values = worksheet.get_all_values()

        if not all_values or len(all_values) < 3:
            log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
            return []

        log.info(f"[INFO] Sheet has {len(all_values)} rows total")
        headers = all_values[2]
        log.info(f"[INFO] Columns found: {headers}")

        contacts = []
        try:
            job_role_idx  = headers.index("Job Role")
            company_idx   = headers.index("Company")
            priority_idx  = headers.index("Priority")
            name_idx      = headers.index("Name")
            title_idx     = headers.index("Title / Role")
            email_idx     = headers.index("Contact Email")
            outreach_idx  = headers.index("Outreach Email (Agent)")
            sent_idx      = headers.index("Sent") if "Sent" in headers else -1
        except ValueError as e:
            log.error(f"[ERROR] Required column not found: {e}")
            log.error(f"[ERROR] Available columns: {headers}")
            return []

        for row_idx, row in enumerate(all_values[3:], start=4):
            try:
                if len(row) < max(email_idx, outreach_idx) + 1:
                    continue
                email = row[email_idx].strip() if email_idx < len(row) else ""
                if not email or "@" not in email:
                    continue
                if sent_idx >= 0 and sent_idx < len(row):
                    sent_status = row[sent_idx].strip().lower()
                    if sent_status in ("yes", "true", "sent", "[sent]"):
                        continue
                contact = {
                    "row_number":    row_idx,
                    "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
                    "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
                    "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
                    "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
                    "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
                    "email":         email,
                    "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
                }
                contacts.append(contact)
            except Exception as e:
                log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
                continue

        log.info(f"[OK] Loaded {len(contacts)} contacts ready to send")
        return contacts

    except Exception as e:
        log.error(f"[ERROR] Failed to read sheet: {e}")
        import traceback
        log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
        return []

# ═══════════════════════════════════════════════════════════════════════════════
# EMAIL PERSONALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

def personalize_email(subject, body, contact, sender):
    """Replace placeholders"""
    for text in [subject, body]:
        pass  # operate below
    subject = subject.replace("[Hiring Manager's Name]", contact["name"])
    subject = subject.replace("[Your Name]", sender["name"])
    subject = subject.replace("[Your Position]", "Consultant")
    subject = subject.replace("[Company]", contact["company"])

    body = body.replace("[Hiring Manager's Name]", contact["name"])
    body = body.replace("[Your Name]", sender["name"])
    body = body.replace("[Your Position]", "Consultant")
    body = body.replace("[Company]", contact["company"])

    return subject, body

# ═══════════════════════════════════════════════════════════════════════════════
# SMTP - WITH CC AND FORMATTING
# ═══════════════════════════════════════════════════════════════════════════════

def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
    """Send email with CC support and HTML signature"""
    try:
        msg = MIMEMultipart('alternative')
        msg["From"]    = f"{sender['name']} <{sender['email']}>"
        msg["To"]      = recipient_email
        msg["Subject"] = subject

        if cc_email:
            msg["Cc"] = cc_email
        if reply_to:
            msg["Reply-To"] = reply_to

        # Format body as HTML and inject proper signature
        html_body = format_email_body(body, sender)
        msg.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(sender["email"], sender["password"])
            server.send_message(msg)

        return True, None

    except Exception as e:
        return False, str(e)

# ═══════════════════════════════════════════════════════════════════════════════
# MONGODB
# ═══════════════════════════════════════════════════════════════════════════════

def get_mongodb():
    if not MONGODB_AVAILABLE:
        return None
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        return client[MONGO_DB]
    except Exception as e:
        log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
        return None

def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
    if db is None:
        return
    try:
        doc = {
            "timestamp":     datetime.now(timezone.utc),
            "contact_name":  contact["name"],
            "contact_email": contact["email"],
            "company":       contact["company"],
            "sender_name":   sender["name"],
            "sender_email":  sender["email"],
            "cc_email":      cc_email,
            "subject":       subject[:100],
            "status":        "sent" if success else "failed",
            "error":         error,
            "sheet_row":     contact["row_number"]
        }
        db.google_sheet_emails.insert_one(doc)
    except Exception as e:
        log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# ═══════════════════════════════════════════════════════════════════════════════
# MARK SENT
# ═══════════════════════════════════════════════════════════════════════════════

def mark_sent_in_sheet(worksheet, row_number, success):
    try:
        headers = worksheet.row_values(3)
        if "Sent" in headers:
            sent_col = headers.index("Sent") + 1
            status = "[SENT]" if success else "[FAILED]"
            worksheet.update_cell(row_number, sent_col, status)
    except Exception as e:
        log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    log.info("\n" + "="*70)
    log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH INDIVIDUAL CC EMAILS")
    log.info("="*70 + "\n")

    gc = authenticate_google_sheets()
    if gc is None:
        log.error("[ERROR] Cannot proceed without Google Sheets")
        return

    db = get_mongodb()
    if db is not None:
        log.info("[OK] MongoDB connected")
    else:
        log.warning("[WARNING] MongoDB unavailable")

    contacts = read_contacts_from_sheet(gc)
    if not contacts:
        log.error("[ERROR] No contacts to send")
        return

    try:
        spreadsheet = gc.open(GOOGLE_SHEET_NAME)
        worksheet   = spreadsheet.worksheet(SHEET_TAB)
    except Exception as e:
        log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
        worksheet = None

    log.info("\n" + "="*70)
    log.info("[STATS] SENDING CONFIGURATION")
    log.info("="*70)
    log.info(f"Total contacts:   {len(contacts)}")
    log.info(f"Batch size:       {BATCH_SIZE} email(s)")
    log.info(f"Batch interval:   {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
    log.info(f"\nCC EMAILS BY SENDER:")
    for s in SENDER_ACCOUNTS:
        log.info(f"  {s['name']:12} → {s['cc_email']}")
    log.info(f"\nSignature format: Name / Consultant / websites (auto-appended)")
    total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
    log.info(f"Estimated time:   {total_hours:.1f} hours ({total_hours/24:.1f} days)")
    log.info("="*70 + "\n")

    sender_index = 0
    sent_count   = 0
    failed_count = 0

    for batch_start in range(0, len(contacts), BATCH_SIZE):
        batch = contacts[batch_start:batch_start + BATCH_SIZE]

        for contact in batch:
            try:
                sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
                sender_index += 1

                raw_body = contact["outreach_email"]

                extracted_subject = extract_subject(raw_body)
                subject = extracted_subject if extracted_subject else (
                    raw_body.split("\n")[0] if raw_body else "Security Opportunity"
                )

                subject, body = personalize_email(subject, raw_body, contact, sender)

                log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
                log.info(f"        From:    {sender['name']}")
                log.info(f"        Company: {contact['company']}")
                log.info(f"        CC:      {sender['cc_email']}")
                log.info(f"        Subject: {subject[:50]}...")

                success, error = send_email(
                    sender,
                    contact["email"],
                    subject,
                    body,
                    sender["reply_to"],
                    cc_email=sender["cc_email"]
                )

                if success:
                    log.info(f"        Status:  [OK] SENT")
                    sent_count += 1
                    if worksheet:
                        mark_sent_in_sheet(worksheet, contact["row_number"], True)
                else:
                    log.error(f"        Status:  [FAILED] {error[:60]}")
                    failed_count += 1
                    if worksheet:
                        mark_sent_in_sheet(worksheet, contact["row_number"], False)

                if db is not None:
                    log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

            except Exception as e:
                log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
                failed_count += 1

        if batch_start + BATCH_SIZE < len(contacts):
            remaining = len(contacts) - (batch_start + BATCH_SIZE)
            log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
            time.sleep(BATCH_INTERVAL_SECONDS)

    log.info("\n" + "="*70)
    log.info("[COMPLETE] ALL EMAILS PROCESSED")
    log.info("="*70)
    log.info(f"[RESULT] Sent:   {sent_count}")
    log.info(f"[RESULT] Failed: {failed_count}")
    log.info(f"[RESULT] Total:  {sent_count + failed_count}")
    if sent_count + failed_count > 0:
        rate = (sent_count / (sent_count + failed_count)) * 100
        log.info(f"[RESULT] Success Rate: {rate:.1f}%")
    log.info("="*70 + "\n")

if __name__ == "__main__":
    main()


