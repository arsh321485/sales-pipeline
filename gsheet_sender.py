# # # # # #!/usr/bin/env python
# # # # # # -*- coding: utf-8 -*-
# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # import os
# # # # # import sys
# # # # # import time
# # # # # import smtplib
# # # # # import logging
# # # # # import re
# # # # # from datetime import datetime, timezone
# # # # # from email.mime.text import MIMEText
# # # # # from email.mime.multipart import MIMEMultipart
# # # # # from dotenv import load_dotenv

# # # # # load_dotenv()

# # # # # # Handle Unicode on Windows
# # # # # if sys.platform == 'win32':
# # # # #     import io
# # # # #     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# # # # # try:
# # # # #     from pymongo import MongoClient
# # # # #     MONGODB_AVAILABLE = True
# # # # # except ImportError:
# # # # #     MONGODB_AVAILABLE = False

# # # # # try:
# # # # #     from google.oauth2.service_account import Credentials
# # # # #     import gspread
# # # # #     GSHEETS_AVAILABLE = True
# # # # # except ImportError:
# # # # #     GSHEETS_AVAILABLE = False

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # CONFIGURATION
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # GOOGLE_SHEET_NAME = "linkedin_msg"
# # # # # SHEET_TAB = "master_contacts"

# # # # # MONGO_URI = os.getenv("MONGO_URI")
# # # # # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # # # # SMTP_SERVER = "mail.secureitlab.org"
# # # # # SMTP_PORT = 587

# # # # # BATCH_SIZE = 1
# # # # # BATCH_INTERVAL_SECONDS = 300

# # # # # # START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# # # # # # Header is row 3, so data starts at row 4
# # # # # START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

# # # # # # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# # # # # SENDER_ACCOUNTS = [
# # # # #     {
# # # # #         "name": "Ashish Sharma",
# # # # #         "email": "ashish.sharma@secureitlab.org",
# # # # #         "reply_to": "ashish@secureitlabservices.com",
# # # # #         "password": os.getenv("EMAIL_PASSWORD_1"),
# # # # #         "cc_email": "nehaalapati2005@gmail.com"
# # # # #     },
# # # # #     {
# # # # #         "name": "Yash Rohatgi",
# # # # #         "email": "yash@secureitlab.org",
# # # # #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# # # # #         "password": os.getenv("EMAIL_PASSWORD_2"),
# # # # #         "cc_email": "yash.rohatgi@secureitlabservices.com"
# # # # #     },
# # # # #     {
# # # # #         "name": "Abdu Nafih",
# # # # #         "email": "abdu.nafih@secureitlab.org",
# # # # #         "reply_to": "abdu.nafih@secureitlabservices.com",
# # # # #         "password": os.getenv("EMAIL_PASSWORD_3"),
# # # # #         "cc_email": "abdu.nafih@secureitlabservices.com"
# # # # #     },
# # # # #     {
# # # # #         "name": "Subeer",
# # # # #         "email": "subeer@secureitlab.org",
# # # # #         "reply_to": "subeer@secureitlabservices.com",
# # # # #         "password": os.getenv("EMAIL_PASSWORD_4"),
# # # # #         "cc_email": "subeer@secureitlabservices.com"
# # # # #     },
# # # # # ]

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # LOGGING
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # logging.basicConfig(
# # # # #     level=logging.INFO,
# # # # #     format='%(asctime)s | %(levelname)s | %(message)s',
# # # # #     handlers=[
# # # # #         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
# # # # #         logging.StreamHandler(sys.stdout)
# # # # #     ]
# # # # # )
# # # # # log = logging.getLogger(__name__)

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # EMAIL FORMATTING - AUTOMATIC CLEANUP
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def build_signature(sender):
# # # # #     """
# # # # #     Build a proper HTML signature block:
# # # # #         <Sender Name>
# # # # #         Consultant
# # # # #         secureitlab.com | secureitlabservices.com
# # # # #     Each item on its own line, no inline joining.
# # # # #     """
# # # # #     name = sender["name"]
# # # # #     signature_html = (
# # # # #         '<br>'
# # # # #         '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
# # # # #         f'<strong>{name}</strong><br>'
# # # # #         'Consultant<br>'
# # # # #         '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
# # # # #         ' | '
# # # # #         '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
# # # # #         '</div>'
# # # # #     )
# # # # #     return signature_html


# # # # # def format_email_body(raw_body, sender):
# # # # #     """
# # # # #     Automatically format email body for professional presentation.
# # # # #     - Removes Subject line from body
# # # # #     - Strips the plain-text sign-off lines that contain the sender name / Consultant
# # # # #       (so they don't appear twice once the HTML signature is added)
# # # # #     - Converts paragraphs to HTML
# # # # #     - Appends a clean HTML signature
# # # # #     """

# # # # #     # Step 1: Remove "Subject: ..." line
# # # # #     lines = raw_body.split('\n')
# # # # #     body_lines = []
# # # # #     for line in lines:
# # # # #         if line.strip().lower().startswith('subject:'):
# # # # #             continue
# # # # #         body_lines.append(line)

# # # # #     body = '\n'.join(body_lines).strip()

# # # # #     # Step 2: Remove plain-text sign-off block that contains the sender name
# # # # #     # This avoids "Best regards, \n Abdu Nafih \n Consultant" appearing before
# # # # #     # the formatted signature.
# # # # #     sender_name_lower = sender["name"].lower()
# # # # #     sign_off_patterns = [
# # # # #         r'(?i)(best regards?|kind regards?|regards?|sincerely|warm regards?)[,.]?\s*\n.*',
# # # # #     ]
# # # # #     for pat in sign_off_patterns:
# # # # #         body = re.sub(pat, '', body, flags=re.DOTALL).strip()

# # # # #     # Also strip any trailing line that is just the sender name or "Consultant ..."
# # # # #     trailing_lines = body.split('\n')
# # # # #     clean_trailing = []
# # # # #     for line in trailing_lines:
# # # # #         stripped = line.strip().lower()
# # # # #         # Remove lines that are just the sender name, "consultant", or "consultant secureitlab*"
# # # # #         if stripped == sender_name_lower:
# # # # #             continue
# # # # #         if re.match(r'^consultant\b', stripped):
# # # # #             continue
# # # # #         clean_trailing.append(line)
# # # # #     body = '\n'.join(clean_trailing).strip()

# # # # #     # Step 3: Clean up spacing
# # # # #     body = re.sub(r'\n\s*\n', '\n\n', body)
# # # # #     body = re.sub(r'  +', ' ', body)

# # # # #     # Step 4: Convert to HTML paragraphs
# # # # #     paragraphs = body.split('\n\n')
# # # # #     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

# # # # #     for para in paragraphs:
# # # # #         para = para.strip()
# # # # #         if para:
# # # # #             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

# # # # #     # Step 5: Append formatted signature
# # # # #     html_body += build_signature(sender)
# # # # #     html_body += '\n</body></html>'

# # # # #     return html_body


# # # # # def extract_subject(raw_body):
# # # # #     """Extract subject from email body if it starts with 'Subject:'"""
# # # # #     for line in raw_body.split('\n'):
# # # # #         if line.strip().lower().startswith('subject:'):
# # # # #             return line.split(':', 1)[1].strip()
# # # # #     return None

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # GOOGLE SHEETS
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def authenticate_google_sheets():
# # # # #     if not GSHEETS_AVAILABLE:
# # # # #         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
# # # # #         return None
# # # # #     try:
# # # # #         if os.path.exists("service_account.json"):
# # # # #             credentials = Credentials.from_service_account_file(
# # # # #                 "service_account.json",
# # # # #                 scopes=[
# # # # #                     'https://www.googleapis.com/auth/spreadsheets',
# # # # #                     'https://www.googleapis.com/auth/drive'
# # # # #                 ]
# # # # #             )
# # # # #             log.info("[OK] Authenticated with Google service account")
# # # # #             return gspread.authorize(credentials)
# # # # #         else:
# # # # #             log.error("[ERROR] service_account.json not found in current folder")
# # # # #             return None
# # # # #     except Exception as e:
# # # # #         log.error(f"[ERROR] Google Sheets auth failed: {e}")
# # # # #         return None

# # # # # def read_contacts_from_sheet(gc, start_row=4):
# # # # #     """
# # # # #     Read contacts from Google Sheet starting from a specific row.
# # # # #     start_row: sheet row number (4 = first data row after header in row 3)
# # # # #     """
# # # # #     try:
# # # # #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# # # # #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
# # # # #         log.info(f"[INFO] Starting from row: {start_row}")

# # # # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # # # #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# # # # #         all_values = worksheet.get_all_values()

# # # # #         if not all_values or len(all_values) < 3:
# # # # #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# # # # #             return []

# # # # #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
# # # # #         headers = all_values[2]  # Row 3 (index 2)
# # # # #         log.info(f"[INFO] Columns found: {headers}")

# # # # #         contacts = []
# # # # #         try:
# # # # #             job_role_idx  = headers.index("Job Role")
# # # # #             company_idx   = headers.index("Company")
# # # # #             priority_idx  = headers.index("Priority")
# # # # #             name_idx      = headers.index("Name")
# # # # #             title_idx     = headers.index("Title / Role")
# # # # #             email_idx     = headers.index("Contact Email")
# # # # #             outreach_idx  = headers.index("Outreach Email (Agent)")
# # # # #             sent_idx      = headers.index("Sent") if "Sent" in headers else -1
# # # # #         except ValueError as e:
# # # # #             log.error(f"[ERROR] Required column not found: {e}")
# # # # #             log.error(f"[ERROR] Available columns: {headers}")
# # # # #             return []

# # # # #         # Calculate starting index (start_row is 1-based, all_values is 0-based)
# # # # #         start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
# # # # #         for row_idx, row in enumerate(all_values[start_index:], start=start_row):
# # # # #             try:
# # # # #                 if len(row) < max(email_idx, outreach_idx) + 1:
# # # # #                     continue
# # # # #                 email = row[email_idx].strip() if email_idx < len(row) else ""
# # # # #                 if not email or "@" not in email:
# # # # #                     continue
# # # # #                 if sent_idx >= 0 and sent_idx < len(row):
# # # # #                     sent_status = row[sent_idx].strip().lower()
# # # # #                     if sent_status in ("yes", "true", "sent", "[sent]"):
# # # # #                         continue
# # # # #                 contact = {
# # # # #                     "row_number":    row_idx,
# # # # #                     "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
# # # # #                     "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
# # # # #                     "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
# # # # #                     "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
# # # # #                     "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
# # # # #                     "email":         email,
# # # # #                     "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
# # # # #                 }
# # # # #                 contacts.append(contact)
# # # # #             except Exception as e:
# # # # #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# # # # #                 continue

# # # # #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send (starting from row {start_row})")
# # # # #         return contacts

# # # # #     except Exception as e:
# # # # #         log.error(f"[ERROR] Failed to read sheet: {e}")
# # # # #         import traceback
# # # # #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# # # # #         return []

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # EMAIL PERSONALIZATION
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def personalize_email(subject, body, contact, sender):
# # # # #     """Replace placeholders"""
# # # # #     for text in [subject, body]:
# # # # #         pass  # operate below
# # # # #     subject = subject.replace("[Hiring Manager's Name]", contact["name"])
# # # # #     subject = subject.replace("[Your Name]", sender["name"])
# # # # #     subject = subject.replace("[Your Position]", "Consultant")
# # # # #     subject = subject.replace("[Company]", contact["company"])

# # # # #     body = body.replace("[Hiring Manager's Name]", contact["name"])
# # # # #     body = body.replace("[Your Name]", sender["name"])
# # # # #     body = body.replace("[Your Position]", "Consultant")
# # # # #     body = body.replace("[Company]", contact["company"])

# # # # #     return subject, body

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # SMTP - WITH CC AND FORMATTING
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# # # # #     """Send email with CC support and HTML signature"""
# # # # #     try:
# # # # #         msg = MIMEMultipart('alternative')
# # # # #         msg["From"]    = f"{sender['name']} <{sender['email']}>"
# # # # #         msg["To"]      = recipient_email
# # # # #         msg["Subject"] = subject

# # # # #         if cc_email:
# # # # #             msg["Cc"] = cc_email
# # # # #         if reply_to:
# # # # #             msg["Reply-To"] = reply_to

# # # # #         # Format body as HTML and inject proper signature
# # # # #         html_body = format_email_body(body, sender)
# # # # #         msg.attach(MIMEText(html_body, 'html'))

# # # # #         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
# # # # #             server.starttls()
# # # # #             server.login(sender["email"], sender["password"])
# # # # #             server.send_message(msg)

# # # # #         return True, None

# # # # #     except Exception as e:
# # # # #         return False, str(e)

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # MONGODB
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def get_mongodb():
# # # # #     if not MONGODB_AVAILABLE:
# # # # #         return None
# # # # #     try:
# # # # #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# # # # #         client.admin.command("ping")
# # # # #         return client[MONGO_DB]
# # # # #     except Exception as e:
# # # # #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# # # # #         return None

# # # # # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# # # # #     if db is None:
# # # # #         return
# # # # #     try:
# # # # #         doc = {
# # # # #             "timestamp":     datetime.now(timezone.utc),
# # # # #             "contact_name":  contact["name"],
# # # # #             "contact_email": contact["email"],
# # # # #             "company":       contact["company"],
# # # # #             "sender_name":   sender["name"],
# # # # #             "sender_email":  sender["email"],
# # # # #             "cc_email":      cc_email,
# # # # #             "subject":       subject[:100],
# # # # #             "status":        "sent" if success else "failed",
# # # # #             "error":         error,
# # # # #             "sheet_row":     contact["row_number"]
# # # # #         }
# # # # #         db.google_sheet_emails.insert_one(doc)
# # # # #     except Exception as e:
# # # # #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # MARK SENT
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def mark_sent_in_sheet(worksheet, row_number, success):
# # # # #     try:
# # # # #         headers = worksheet.row_values(3)
# # # # #         if "Sent" in headers:
# # # # #             sent_col = headers.index("Sent") + 1
# # # # #             status = "[SENT]" if success else "[FAILED]"
# # # # #             worksheet.update_cell(row_number, sent_col, status)
# # # # #     except Exception as e:
# # # # #         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # # MAIN
# # # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # # def main():
# # # # #     log.info("\n" + "="*70)
# # # # #     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH INDIVIDUAL CC EMAILS")
# # # # #     log.info("="*70 + "\n")

# # # # #     gc = authenticate_google_sheets()
# # # # #     if gc is None:
# # # # #         log.error("[ERROR] Cannot proceed without Google Sheets")
# # # # #         return

# # # # #     db = get_mongodb()
# # # # #     if db is not None:
# # # # #         log.info("[OK] MongoDB connected")
# # # # #     else:
# # # # #         log.warning("[WARNING] MongoDB unavailable")

# # # # #     # Read contacts starting from START_ROW
# # # # #     contacts = read_contacts_from_sheet(gc, start_row=START_ROW)
# # # # #     if not contacts:
# # # # #         log.error("[ERROR] No contacts to send")
# # # # #         return

# # # # #     try:
# # # # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # # # #         worksheet   = spreadsheet.worksheet(SHEET_TAB)
# # # # #     except Exception as e:
# # # # #         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
# # # # #         worksheet = None

# # # # #     log.info("\n" + "="*70)
# # # # #     log.info("[STATS] SENDING CONFIGURATION")
# # # # #     log.info("="*70)
# # # # #     log.info(f"Starting row:     {START_ROW}")
# # # # #     log.info(f"Total contacts:   {len(contacts)}")
# # # # #     log.info(f"Batch size:       {BATCH_SIZE} email(s)")
# # # # #     log.info(f"Batch interval:   {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# # # # #     log.info(f"\nCC EMAILS BY SENDER:")
# # # # #     for s in SENDER_ACCOUNTS:
# # # # #         log.info(f"  {s['name']:12} → {s['cc_email']}")
# # # # #     log.info(f"\nSignature format: Name / Consultant / websites (auto-appended)")
# # # # #     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
# # # # #     log.info(f"Estimated time:   {total_hours:.1f} hours ({total_hours/24:.1f} days)")
# # # # #     log.info("="*70 + "\n")

# # # # #     sender_index = 0
# # # # #     sent_count   = 0
# # # # #     failed_count = 0

# # # # #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# # # # #         batch = contacts[batch_start:batch_start + BATCH_SIZE]

# # # # #         for contact in batch:
# # # # #             try:
# # # # #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# # # # #                 sender_index += 1

# # # # #                 raw_body = contact["outreach_email"]

# # # # #                 extracted_subject = extract_subject(raw_body)
# # # # #                 subject = extracted_subject if extracted_subject else (
# # # # #                     raw_body.split("\n")[0] if raw_body else "Security Opportunity"
# # # # #                 )

# # # # #                 subject, body = personalize_email(subject, raw_body, contact, sender)

# # # # #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# # # # #                 log.info(f"        From:    {sender['name']}")
# # # # #                 log.info(f"        Company: {contact['company']}")
# # # # #                 log.info(f"        CC:      {sender['cc_email']}")
# # # # #                 log.info(f"        Subject: {subject[:50]}...")

# # # # #                 success, error = send_email(
# # # # #                     sender,
# # # # #                     contact["email"],
# # # # #                     subject,
# # # # #                     body,
# # # # #                     sender["reply_to"],
# # # # #                     cc_email=sender["cc_email"]
# # # # #                 )

# # # # #                 if success:
# # # # #                     log.info(f"        Status:  [OK] SENT")
# # # # #                     sent_count += 1
# # # # #                     if worksheet:
# # # # #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# # # # #                 else:
# # # # #                     log.error(f"        Status:  [FAILED] {error[:60]}")
# # # # #                     failed_count += 1
# # # # #                     if worksheet:
# # # # #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)

# # # # #                 if db is not None:
# # # # #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

# # # # #             except Exception as e:
# # # # #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# # # # #                 failed_count += 1

# # # # #         if batch_start + BATCH_SIZE < len(contacts):
# # # # #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# # # # #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
# # # # #             time.sleep(BATCH_INTERVAL_SECONDS)

# # # # #     log.info("\n" + "="*70)
# # # # #     log.info("[COMPLETE] ALL EMAILS PROCESSED")
# # # # #     log.info("="*70)
# # # # #     log.info(f"[RESULT] Sent:   {sent_count}")
# # # # #     log.info(f"[RESULT] Failed: {failed_count}")
# # # # #     log.info(f"[RESULT] Total:  {sent_count + failed_count}")
# # # # #     if sent_count + failed_count > 0:
# # # # #         rate = (sent_count / (sent_count + failed_count)) * 100
# # # # #         log.info(f"[RESULT] Success Rate: {rate:.1f}%")
# # # # #     log.info("="*70 + "\n")

# # # # # if __name__ == "__main__":
# # # # #     main()































# # # # #!/usr/bin/env python
# # # # # -*- coding: utf-8 -*-
# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # import os
# # # # import sys
# # # # import time
# # # # import smtplib
# # # # import logging
# # # # import re
# # # # from datetime import datetime, timezone
# # # # from email.mime.text import MIMEText
# # # # from email.mime.multipart import MIMEMultipart
# # # # from dotenv import load_dotenv

# # # # load_dotenv()

# # # # # Handle Unicode on Windows
# # # # if sys.platform == 'win32':
# # # #     import io
# # # #     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# # # # try:
# # # #     from pymongo import MongoClient
# # # #     MONGODB_AVAILABLE = True
# # # # except ImportError:
# # # #     MONGODB_AVAILABLE = False

# # # # try:
# # # #     from google.oauth2.service_account import Credentials
# # # #     import gspread
# # # #     GSHEETS_AVAILABLE = True
# # # # except ImportError:
# # # #     GSHEETS_AVAILABLE = False

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # CONFIGURATION
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # GOOGLE_SHEET_NAME = "linkedin_msg"
# # # # SHEET_TAB = "master_contacts"

# # # # MONGO_URI = os.getenv("MONGO_URI")
# # # # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # # # SMTP_SERVER = "mail.secureitlab.org"
# # # # SMTP_PORT = 587

# # # # BATCH_SIZE = 1
# # # # BATCH_INTERVAL_SECONDS = 300

# # # # # START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# # # # # Header is row 3, so data starts at row 4
# # # # START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

# # # # # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# # # # SENDER_ACCOUNTS = [
# # # #     {
# # # #         "name": "Ashish Sharma",
# # # #         "email": "ashish.sharma@secureitlab.org",
# # # #         "reply_to": "ashish@secureitlabservices.com",
# # # #         "password": os.getenv("EMAIL_PASSWORD_1"),
# # # #         "cc_email": "nehaalapati2005@gmail.com"
# # # #     },
# # # #     {
# # # #         "name": "Yash Rohatgi",
# # # #         "email": "yash@secureitlab.org",
# # # #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# # # #         "password": os.getenv("EMAIL_PASSWORD_2"),
# # # #         "cc_email": "yash.rohatgi@secureitlabservices.com"
# # # #     },
# # # #     {
# # # #         "name": "Abdu Nafih",
# # # #         "email": "abdu.nafih@secureitlab.org",
# # # #         "reply_to": "abdu.nafih@secureitlabservices.com",
# # # #         "password": os.getenv("EMAIL_PASSWORD_3"),
# # # #         "cc_email": "abdu.nafih@secureitlabservices.com"
# # # #     },
# # # #     {
# # # #         "name": "Subeer",
# # # #         "email": "subeer@secureitlab.org",
# # # #         "reply_to": "subeer@secureitlabservices.com",
# # # #         "password": os.getenv("EMAIL_PASSWORD_4"),
# # # #         "cc_email": "subeer@secureitlabservices.com"
# # # #     },
# # # # ]

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # LOGGING
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # logging.basicConfig(
# # # #     level=logging.INFO,
# # # #     format='%(asctime)s | %(levelname)s | %(message)s',
# # # #     handlers=[
# # # #         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
# # # #         logging.StreamHandler(sys.stdout)
# # # #     ]
# # # # )
# # # # log = logging.getLogger(__name__)

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # EMAIL FORMATTING - AUTOMATIC CLEANUP
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def build_signature(sender):
# # # #     """
# # # #     Build a proper HTML signature block:
# # # #         <Sender Name>
# # # #         Consultant
# # # #         secureitlab.com | secureitlabservices.com
# # # #     Each item on its own line, no inline joining.
# # # #     """
# # # #     name = sender["name"]
# # # #     signature_html = (
# # # #         '<br>'
# # # #         '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
# # # #         f'<strong>{name}</strong><br>'
# # # #         'Consultant<br>'
# # # #         '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
# # # #         ' | '
# # # #         '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
# # # #         '</div>'
# # # #     )
# # # #     return signature_html


# # # # def format_email_body(raw_body, sender):
# # # #     """
# # # #     Automatically format email body for professional presentation.
# # # #     - Removes Subject line from body
# # # #     - Strips the plain-text sign-off lines that contain the sender name / Consultant
# # # #       (so they don't appear twice once the HTML signature is added)
# # # #     - Converts paragraphs to HTML
# # # #     - Appends a clean HTML signature
# # # #     """

# # # #     # Step 1: Remove "Subject: ..." line
# # # #     lines = raw_body.split('\n')
# # # #     body_lines = []
# # # #     for line in lines:
# # # #         if line.strip().lower().startswith('subject:'):
# # # #             continue
# # # #         body_lines.append(line)

# # # #     body = '\n'.join(body_lines).strip()

# # # #     # Step 2: Remove plain-text sign-off block that contains the sender name
# # # #     # This avoids "Best regards, \n Abdu Nafih \n Consultant" appearing before
# # # #     # the formatted signature.
# # # #     sender_name_lower = sender["name"].lower()
# # # #     sign_off_patterns = [
# # # #         r'(?i)(best regards?|kind regards?|regards?|sincerely|warm regards?)[,.]?\s*\n.*',
# # # #     ]
# # # #     for pat in sign_off_patterns:
# # # #         body = re.sub(pat, '', body, flags=re.DOTALL).strip()

# # # #     # Also strip any trailing line that is just the sender name or "Consultant ..."
# # # #     trailing_lines = body.split('\n')
# # # #     clean_trailing = []
# # # #     for line in trailing_lines:
# # # #         stripped = line.strip().lower()
# # # #         # Remove lines that are just the sender name, "consultant", or "consultant secureitlab*"
# # # #         if stripped == sender_name_lower:
# # # #             continue
# # # #         if re.match(r'^consultant\b', stripped):
# # # #             continue
# # # #         clean_trailing.append(line)
# # # #     body = '\n'.join(clean_trailing).strip()

# # # #     # Step 3: Clean up spacing
# # # #     body = re.sub(r'\n\s*\n', '\n\n', body)
# # # #     body = re.sub(r'  +', ' ', body)

# # # #     # Step 4: Convert to HTML paragraphs
# # # #     paragraphs = body.split('\n\n')
# # # #     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

# # # #     for para in paragraphs:
# # # #         para = para.strip()
# # # #         if para:
# # # #             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

# # # #     # Step 5: Append formatted signature
# # # #     html_body += build_signature(sender)
# # # #     html_body += '\n</body></html>'

# # # #     return html_body


# # # # def extract_subject(raw_body):
# # # #     """Extract subject from email body if it starts with 'Subject:'"""
# # # #     for line in raw_body.split('\n'):
# # # #         if line.strip().lower().startswith('subject:'):
# # # #             return line.split(':', 1)[1].strip()
# # # #     return None

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # EMAIL PERSONALIZATION - SMART PLACEHOLDER REPLACEMENT
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def personalize_email(subject, body, contact, sender):
# # # #     """
# # # #     Replace placeholders intelligently:
    
# # # #     EXACT MATCHES:
# # # #     - [Hiring Manager's Name] / [Hiring Manager Name] → contact name
# # # #     - [Company] / [Company Name] → contact company
# # # #     - [Your Name] → sender name
# # # #     - [Your Position] → "Consultant"
# # # #     - [Your Title] / [Your Job Title] → contact job title
    
# # # #     SMART MATCHES (contains job/title/role/position):
# # # #     - [specific job title] → contact job title
# # # #     - [job role] → contact job title
# # # #     - Any bracket with job/title/role → contact job title
# # # #     """
    
# # # #     # Define standard exact replacements
# # # #     replacements = {
# # # #         "[Hiring Manager's Name]": contact["name"],
# # # #         "[Hiring Manager Name]": contact["name"],
# # # #         "[Your Name]": sender["name"],
# # # #         "[Your Position]": "Consultant",
# # # #         "[Your Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# # # #         "[Your Job Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# # # #         "[Company]": contact["company"],
# # # #         "[Company Name]": contact["company"],
# # # #     }
    
# # # #     # Default job title fallback
# # # #     default_job_title = contact["title"] if contact["title"] else "Cybersecurity Professional"
    
# # # #     # Pattern to find bracketed text containing job/title/role/position keywords
# # # #     bracket_pattern = r'\[([^\]]*(?:job|title|role|position)[^\]]*)\]'
    
# # # #     # ===== REPLACE SUBJECT =====
# # # #     for key, value in replacements.items():
# # # #         subject = subject.replace(key, value)
    
# # # #     # Smart replacement for job title brackets in subject
# # # #     subject = re.sub(
# # # #         bracket_pattern,
# # # #         default_job_title,
# # # #         subject,
# # # #         flags=re.IGNORECASE
# # # #     )
    
# # # #     # ===== REPLACE BODY =====
# # # #     for key, value in replacements.items():
# # # #         body = body.replace(key, value)
    
# # # #     # Smart replacement for job title brackets in body
# # # #     body = re.sub(
# # # #         bracket_pattern,
# # # #         default_job_title,
# # # #         body,
# # # #         flags=re.IGNORECASE
# # # #     )
    
# # # #     return subject, body

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # GOOGLE SHEETS
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def authenticate_google_sheets():
# # # #     if not GSHEETS_AVAILABLE:
# # # #         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
# # # #         return None
# # # #     try:
# # # #         if os.path.exists("service_account.json"):
# # # #             credentials = Credentials.from_service_account_file(
# # # #                 "service_account.json",
# # # #                 scopes=[
# # # #                     'https://www.googleapis.com/auth/spreadsheets',
# # # #                     'https://www.googleapis.com/auth/drive'
# # # #                 ]
# # # #             )
# # # #             log.info("[OK] Authenticated with Google service account")
# # # #             return gspread.authorize(credentials)
# # # #         else:
# # # #             log.error("[ERROR] service_account.json not found in current folder")
# # # #             return None
# # # #     except Exception as e:
# # # #         log.error(f"[ERROR] Google Sheets auth failed: {e}")
# # # #         return None

# # # # def read_contacts_from_sheet(gc, start_row=4):
# # # #     """
# # # #     Read contacts from Google Sheet starting from a specific row.
# # # #     start_row: sheet row number (4 = first data row after header in row 3)
# # # #     """
# # # #     try:
# # # #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# # # #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
# # # #         log.info(f"[INFO] Starting from row: {start_row}")

# # # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # # #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# # # #         all_values = worksheet.get_all_values()

# # # #         if not all_values or len(all_values) < 3:
# # # #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# # # #             return []

# # # #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
# # # #         headers = all_values[2]  # Row 3 (index 2)
# # # #         log.info(f"[INFO] Columns found: {headers}")

# # # #         contacts = []
# # # #         try:
# # # #             job_role_idx  = headers.index("Job Role")
# # # #             company_idx   = headers.index("Company")
# # # #             priority_idx  = headers.index("Priority")
# # # #             name_idx      = headers.index("Name")
# # # #             title_idx     = headers.index("Title / Role")
# # # #             email_idx     = headers.index("Contact Email")
# # # #             outreach_idx  = headers.index("Outreach Email (Agent)")
# # # #             sent_idx      = headers.index("Sent") if "Sent" in headers else -1
# # # #         except ValueError as e:
# # # #             log.error(f"[ERROR] Required column not found: {e}")
# # # #             log.error(f"[ERROR] Available columns: {headers}")
# # # #             return []

# # # #         # Calculate starting index (start_row is 1-based, all_values is 0-based)
# # # #         start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
# # # #         for row_idx, row in enumerate(all_values[start_index:], start=start_row):
# # # #             try:
# # # #                 if len(row) < max(email_idx, outreach_idx) + 1:
# # # #                     continue
# # # #                 email = row[email_idx].strip() if email_idx < len(row) else ""
# # # #                 if not email or "@" not in email:
# # # #                     continue
# # # #                 if sent_idx >= 0 and sent_idx < len(row):
# # # #                     sent_status = row[sent_idx].strip().lower()
# # # #                     if sent_status in ("yes", "true", "sent", "[sent]"):
# # # #                         continue
# # # #                 contact = {
# # # #                     "row_number":    row_idx,
# # # #                     "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
# # # #                     "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
# # # #                     "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
# # # #                     "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
# # # #                     "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
# # # #                     "email":         email,
# # # #                     "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
# # # #                 }
# # # #                 contacts.append(contact)
# # # #             except Exception as e:
# # # #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# # # #                 continue

# # # #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send (starting from row {start_row})")
# # # #         return contacts

# # # #     except Exception as e:
# # # #         log.error(f"[ERROR] Failed to read sheet: {e}")
# # # #         import traceback
# # # #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# # # #         return []

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # SMTP - WITH CC AND FORMATTING
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# # # #     """Send email with CC support and HTML signature"""
# # # #     try:
# # # #         msg = MIMEMultipart('alternative')
# # # #         msg["From"]    = f"{sender['name']} <{sender['email']}>"
# # # #         msg["To"]      = recipient_email
# # # #         msg["Subject"] = subject

# # # #         if cc_email:
# # # #             msg["Cc"] = cc_email
# # # #         if reply_to:
# # # #             msg["Reply-To"] = reply_to

# # # #         # Format body as HTML and inject proper signature
# # # #         html_body = format_email_body(body, sender)
# # # #         msg.attach(MIMEText(html_body, 'html'))

# # # #         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
# # # #             server.starttls()
# # # #             server.login(sender["email"], sender["password"])
# # # #             server.send_message(msg)

# # # #         return True, None

# # # #     except Exception as e:
# # # #         return False, str(e)

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # MONGODB
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def get_mongodb():
# # # #     if not MONGODB_AVAILABLE:
# # # #         return None
# # # #     try:
# # # #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# # # #         client.admin.command("ping")
# # # #         return client[MONGO_DB]
# # # #     except Exception as e:
# # # #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# # # #         return None

# # # # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# # # #     if db is None:
# # # #         return
# # # #     try:
# # # #         doc = {
# # # #             "timestamp":     datetime.now(timezone.utc),
# # # #             "contact_name":  contact["name"],
# # # #             "contact_email": contact["email"],
# # # #             "company":       contact["company"],
# # # #             "sender_name":   sender["name"],
# # # #             "sender_email":  sender["email"],
# # # #             "cc_email":      cc_email,
# # # #             "subject":       subject[:100],
# # # #             "status":        "sent" if success else "failed",
# # # #             "error":         error,
# # # #             "sheet_row":     contact["row_number"]
# # # #         }
# # # #         db.google_sheet_emails.insert_one(doc)
# # # #     except Exception as e:
# # # #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # MARK SENT
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def mark_sent_in_sheet(worksheet, row_number, success):
# # # #     try:
# # # #         headers = worksheet.row_values(3)
# # # #         if "Sent" in headers:
# # # #             sent_col = headers.index("Sent") + 1
# # # #             status = "[SENT]" if success else "[FAILED]"
# # # #             worksheet.update_cell(row_number, sent_col, status)
# # # #     except Exception as e:
# # # #         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # # MAIN
# # # # # ═══════════════════════════════════════════════════════════════════════════════

# # # # def main():
# # # #     log.info("\n" + "="*70)
# # # #     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH INDIVIDUAL CC EMAILS")
# # # #     log.info("="*70 + "\n")

# # # #     gc = authenticate_google_sheets()
# # # #     if gc is None:
# # # #         log.error("[ERROR] Cannot proceed without Google Sheets")
# # # #         return

# # # #     db = get_mongodb()
# # # #     if db is not None:
# # # #         log.info("[OK] MongoDB connected")
# # # #     else:
# # # #         log.warning("[WARNING] MongoDB unavailable")

# # # #     # Read contacts starting from START_ROW
# # # #     contacts = read_contacts_from_sheet(gc, start_row=START_ROW)
# # # #     if not contacts:
# # # #         log.error("[ERROR] No contacts to send")
# # # #         return

# # # #     try:
# # # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # # #         worksheet   = spreadsheet.worksheet(SHEET_TAB)
# # # #     except Exception as e:
# # # #         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
# # # #         worksheet = None

# # # #     log.info("\n" + "="*70)
# # # #     log.info("[STATS] SENDING CONFIGURATION")
# # # #     log.info("="*70)
# # # #     log.info(f"Starting row:     {START_ROW}")
# # # #     log.info(f"Total contacts:   {len(contacts)}")
# # # #     log.info(f"Batch size:       {BATCH_SIZE} email(s)")
# # # #     log.info(f"Batch interval:   {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# # # #     log.info(f"\nCC EMAILS BY SENDER:")
# # # #     for s in SENDER_ACCOUNTS:
# # # #         log.info(f"  {s['name']:12} → {s['cc_email']}")
# # # #     log.info(f"\nSignature format: Name / Consultant / websites (auto-appended)")
# # # #     log.info(f"Placeholder replacement: Smart detection of [Company], [Hiring Manager's Name], [Job Title]")
# # # #     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
# # # #     log.info(f"Estimated time:   {total_hours:.1f} hours ({total_hours/24:.1f} days)")
# # # #     log.info("="*70 + "\n")

# # # #     sender_index = 0
# # # #     sent_count   = 0
# # # #     failed_count = 0

# # # #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# # # #         batch = contacts[batch_start:batch_start + BATCH_SIZE]

# # # #         for contact in batch:
# # # #             try:
# # # #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# # # #                 sender_index += 1

# # # #                 raw_body = contact["outreach_email"]

# # # #                 extracted_subject = extract_subject(raw_body)
# # # #                 subject = extracted_subject if extracted_subject else (
# # # #                     raw_body.split("\n")[0] if raw_body else "Security Opportunity"
# # # #                 )

# # # #                 subject, body = personalize_email(subject, raw_body, contact, sender)

# # # #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# # # #                 log.info(f"        From:    {sender['name']}")
# # # #                 log.info(f"        Company: {contact['company']}")
# # # #                 log.info(f"        CC:      {sender['cc_email']}")
# # # #                 log.info(f"        Subject: {subject[:50]}...")

# # # #                 success, error = send_email(
# # # #                     sender,
# # # #                     contact["email"],
# # # #                     subject,
# # # #                     body,
# # # #                     sender["reply_to"],
# # # #                     cc_email=sender["cc_email"]
# # # #                 )

# # # #                 if success:
# # # #                     log.info(f"        Status:  [OK] SENT")
# # # #                     sent_count += 1
# # # #                     if worksheet:
# # # #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# # # #                 else:
# # # #                     log.error(f"        Status:  [FAILED] {error[:60]}")
# # # #                     failed_count += 1
# # # #                     if worksheet:
# # # #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)

# # # #                 if db is not None:
# # # #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

# # # #             except Exception as e:
# # # #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# # # #                 failed_count += 1

# # # #         if batch_start + BATCH_SIZE < len(contacts):
# # # #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# # # #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
# # # #             time.sleep(BATCH_INTERVAL_SECONDS)

# # # #     log.info("\n" + "="*70)
# # # #     log.info("[COMPLETE] ALL EMAILS PROCESSED")
# # # #     log.info("="*70)
# # # #     log.info(f"[RESULT] Sent:   {sent_count}")
# # # #     log.info(f"[RESULT] Failed: {failed_count}")
# # # #     log.info(f"[RESULT] Total:  {sent_count + failed_count}")
# # # #     if sent_count + failed_count > 0:
# # # #         rate = (sent_count / (sent_count + failed_count)) * 100
# # # #         log.info(f"[RESULT] Success Rate: {rate:.1f}%")
# # # #     log.info("="*70 + "\n")

# # # # if __name__ == "__main__":
# # # #     main()


































# # # #!/usr/bin/env python
# # # # -*- coding: utf-8 -*-
# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # import os
# # # import sys
# # # import time
# # # import smtplib
# # # import logging
# # # import re
# # # from datetime import datetime, timezone
# # # from email.mime.text import MIMEText
# # # from email.mime.multipart import MIMEMultipart
# # # from dotenv import load_dotenv

# # # load_dotenv()

# # # # Handle Unicode on Windows
# # # if sys.platform == 'win32':
# # #     import io
# # #     sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# # # try:
# # #     from pymongo import MongoClient
# # #     MONGODB_AVAILABLE = True
# # # except ImportError:
# # #     MONGODB_AVAILABLE = False

# # # try:
# # #     from google.oauth2.service_account import Credentials
# # #     import gspread
# # #     GSHEETS_AVAILABLE = True
# # # except ImportError:
# # #     GSHEETS_AVAILABLE = False

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # CONFIGURATION
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # GOOGLE_SHEET_NAME = "linkedin_msg"
# # # SHEET_TAB = "master_contacts"

# # # MONGO_URI = os.getenv("MONGO_URI")
# # # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # # SMTP_SERVER = "mail.secureitlab.org"
# # # SMTP_PORT = 587

# # # BATCH_SIZE = 1
# # # BATCH_INTERVAL_SECONDS = 300

# # # # START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# # # # Header is row 3, so data starts at row 4
# # # START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

# # # # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# # # SENDER_ACCOUNTS = [
# # #     {
# # #         "name": "Ashish Sharma",
# # #         "email": "ashish.sharma@secureitlab.org",
# # #         "reply_to": "ashish@secureitlabservices.com",
# # #         "password": os.getenv("EMAIL_PASSWORD_1"),
# # #         "cc_email": "nehaalapati2005@gmail.com"
# # #     },
# # #     {
# # #         "name": "Yash Rohatgi",
# # #         "email": "yash@secureitlab.org",
# # #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# # #         "password": os.getenv("EMAIL_PASSWORD_2"),
# # #         "cc_email": "yash.rohatgi@secureitlabservices.com"
# # #     },
# # #     {
# # #         "name": "Abdu Nafih",
# # #         "email": "abdu.nafih@secureitlab.org",
# # #         "reply_to": "abdu.nafih@secureitlabservices.com",
# # #         "password": os.getenv("EMAIL_PASSWORD_3"),
# # #         "cc_email": "abdu.nafih@secureitlabservices.com"
# # #     },
# # #     {
# # #         "name": "Subeer",
# # #         "email": "subeer@secureitlab.org",
# # #         "reply_to": "subeer@secureitlabservices.com",
# # #         "password": os.getenv("EMAIL_PASSWORD_4"),
# # #         "cc_email": "subeer@secureitlabservices.com"
# # #     },
# # # ]

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # LOGGING
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # logging.basicConfig(
# # #     level=logging.INFO,
# # #     format='%(asctime)s | %(levelname)s | %(message)s',
# # #     handlers=[
# # #         logging.FileHandler('google_sheet_sender.log', encoding='utf-8'),
# # #         logging.StreamHandler(sys.stdout)
# # #     ]
# # # )
# # # log = logging.getLogger(__name__)

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # EMAIL FORMATTING - AUTOMATIC CLEANUP
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def build_signature(sender):
# # #     """
# # #     Build a proper HTML signature block:
# # #         <Sender Name>
# # #         Consultant
# # #         secureitlab.com | secureitlabservices.com
# # #     Each item on its own line, no inline joining.
# # #     """
# # #     name = sender["name"]
# # #     signature_html = (
# # #         '<br>'
# # #         '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
# # #         f'<strong>{name}</strong><br>'
# # #         'Consultant<br>'
# # #         '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
# # #         ' | '
# # #         '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
# # #         '</div>'
# # #     )
# # #     return signature_html


# # # def format_email_body(raw_body, sender):
# # #     """
# # #     Automatically format email body for professional presentation.
# # #     - Removes Subject line from body
# # #     - Removes ALL sign-off blocks (Best/Kind regards, SecureITLab, contact info, etc.)
# # #     - Converts paragraphs to HTML
# # #     - Appends a clean HTML signature
# # #     """

# # #     # Step 1: Remove "Subject: ..." line
# # #     lines = raw_body.split('\n')
# # #     body_lines = []
# # #     for line in lines:
# # #         if line.strip().lower().startswith('subject:'):
# # #             continue
# # #         body_lines.append(line)

# # #     body = '\n'.join(body_lines).strip()

# # #     # Step 2: Remove sign-offs ONLY FROM THE END OF THE EMAIL
# # #     # Work backwards from the end to remove trailing sign-off lines
# # #     # This preserves content in the middle of the email
# # #     lines = body.split('\n')
    
# # #     # Remove empty lines from the end first
# # #     while lines and lines[-1].strip() == '':
# # #         lines.pop()
    
# # #     # Remove sign-off lines from the end (work backwards)
# # #     # Stop when we hit a line that's actual content (not a sign-off)
# # #     sign_off_indicators = [
# # #         'best',
# # #         'regards',
# # #         'sincerely',
# # #         'cheers',
# # #         'warm regards',
# # #         'kind regards',
# # #         'secureitlab',
# # #         'consultant',
# # #         'contact information',
# # #         'your contact',
# # #     ]
    
# # #     # Check if last lines are sign-offs and remove them
# # #     while lines:
# # #         last_line = lines[-1].strip().lower()
        
# # #         # Check if it's a sign-off line
# # #         is_signoff = False
# # #         for indicator in sign_off_indicators:
# # #             if indicator in last_line:
# # #                 is_signoff = True
# # #                 break
        
# # #         # Also check for website links pattern (secureitlab.com | secureitlabservices.com)
# # #         if '.com' in last_line and '|' in last_line:
# # #             is_signoff = True
        
# # #         # Check for bracketed placeholders like [Your Contact Information]
# # #         if re.match(r'^\[.*\]$', last_line):
# # #             is_signoff = True
        
# # #         # Check if it's just the sender name
# # #         if last_line == sender["name"].lower():
# # #             is_signoff = True
        
# # #         # If it's a sign-off, remove it and continue
# # #         if is_signoff:
# # #             lines.pop()
# # #         else:
# # #             # Stop removing - we've hit real content
# # #             break
    
# # #     body = '\n'.join(lines).strip()

# # #     # Step 3: Clean up excess spacing
# # #     body = re.sub(r'\n\s*\n+', '\n\n', body)  # Multiple blank lines → single blank line
# # #     body = re.sub(r'  +', ' ', body)  # Multiple spaces → single space

# # #     # Step 4: Convert to HTML paragraphs
# # #     paragraphs = body.split('\n\n')
# # #     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

# # #     for para in paragraphs:
# # #         para = para.strip()
# # #         if para:
# # #             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

# # #     # Step 5: Append formatted signature (clean HTML signature replaces all sign-offs)
# # #     html_body += build_signature(sender)
# # #     html_body += '\n</body></html>'

# # #     return html_body


# # # def extract_subject(raw_body):
# # #     """Extract subject from email body if it starts with 'Subject:'"""
# # #     for line in raw_body.split('\n'):
# # #         if line.strip().lower().startswith('subject:'):
# # #             return line.split(':', 1)[1].strip()
# # #     return None

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # EMAIL PERSONALIZATION - SMART PLACEHOLDER REPLACEMENT
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def personalize_email(subject, body, contact, sender):
# # #     """
# # #     Replace placeholders intelligently:
    
# # #     EXACT MATCHES:
# # #     - [Hiring Manager's Name] / [Hiring Manager Name] → contact name
# # #     - [Company] / [Company Name] → contact company
# # #     - [Your Name] → sender name
# # #     - [Your Position] → "Consultant"
# # #     - [Your Title] / [Your Job Title] → contact job title
    
# # #     SMART MATCHES (contains job/title/role/position):
# # #     - [specific job title] → contact job title
# # #     - [job role] → contact job title
# # #     - Any bracket with job/title/role → contact job title
# # #     """
    
# # #     # Define standard exact replacements
# # #     replacements = {
# # #         "[Hiring Manager's Name]": contact["name"],
# # #         "[Hiring Manager Name]": contact["name"],
# # #         "[Your Name]": sender["name"],
# # #         "[Your Position]": "Consultant",
# # #         "[Your Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# # #         "[Your Job Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# # #         "[Company]": contact["company"],
# # #         "[Company Name]": contact["company"],
# # #     }
    
# # #     # Default job title fallback
# # #     default_job_title = contact["title"] if contact["title"] else "Cybersecurity Professional"
    
# # #     # Pattern to find bracketed text containing job/title/role/position keywords
# # #     bracket_pattern = r'\[([^\]]*(?:job|title|role|position)[^\]]*)\]'
    
# # #     # ===== REPLACE SUBJECT =====
# # #     for key, value in replacements.items():
# # #         subject = subject.replace(key, value)
    
# # #     # Smart replacement for job title brackets in subject
# # #     subject = re.sub(
# # #         bracket_pattern,
# # #         default_job_title,
# # #         subject,
# # #         flags=re.IGNORECASE
# # #     )
    
# # #     # ===== REPLACE BODY =====
# # #     for key, value in replacements.items():
# # #         body = body.replace(key, value)
    
# # #     # Smart replacement for job title brackets in body
# # #     body = re.sub(
# # #         bracket_pattern,
# # #         default_job_title,
# # #         body,
# # #         flags=re.IGNORECASE
# # #     )
    
# # #     return subject, body

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # GOOGLE SHEETS
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def authenticate_google_sheets():
# # #     if not GSHEETS_AVAILABLE:
# # #         log.error("[ERROR] gspread not installed. Run: pip install gspread google-auth")
# # #         return None
# # #     try:
# # #         if os.path.exists("service_account.json"):
# # #             credentials = Credentials.from_service_account_file(
# # #                 "service_account.json",
# # #                 scopes=[
# # #                     'https://www.googleapis.com/auth/spreadsheets',
# # #                     'https://www.googleapis.com/auth/drive'
# # #                 ]
# # #             )
# # #             log.info("[OK] Authenticated with Google service account")
# # #             return gspread.authorize(credentials)
# # #         else:
# # #             log.error("[ERROR] service_account.json not found in current folder")
# # #             return None
# # #     except Exception as e:
# # #         log.error(f"[ERROR] Google Sheets auth failed: {e}")
# # #         return None

# # # def read_contacts_from_sheet(gc, start_row=4):
# # #     """
# # #     Read contacts from Google Sheet starting from a specific row.
# # #     start_row: sheet row number (4 = first data row after header in row 3)
# # #     """
# # #     try:
# # #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# # #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
# # #         log.info(f"[INFO] Starting from row: {start_row}")

# # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# # #         all_values = worksheet.get_all_values()

# # #         if not all_values or len(all_values) < 3:
# # #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# # #             return []

# # #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
# # #         headers = all_values[2]  # Row 3 (index 2)
# # #         log.info(f"[INFO] Columns found: {headers}")

# # #         contacts = []
# # #         try:
# # #             job_role_idx  = headers.index("Job Role")
# # #             company_idx   = headers.index("Company")
# # #             priority_idx  = headers.index("Priority")
# # #             name_idx      = headers.index("Name")
# # #             title_idx     = headers.index("Title / Role")
# # #             email_idx     = headers.index("Contact Email")
# # #             outreach_idx  = headers.index("Outreach Email (Agent)")
# # #             sent_idx      = headers.index("Sent") if "Sent" in headers else -1
# # #         except ValueError as e:
# # #             log.error(f"[ERROR] Required column not found: {e}")
# # #             log.error(f"[ERROR] Available columns: {headers}")
# # #             return []

# # #         # Calculate starting index (start_row is 1-based, all_values is 0-based)
# # #         start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
# # #         for row_idx, row in enumerate(all_values[start_index:], start=start_row):
# # #             try:
# # #                 if len(row) < max(email_idx, outreach_idx) + 1:
# # #                     continue
# # #                 email = row[email_idx].strip() if email_idx < len(row) else ""
# # #                 if not email or "@" not in email:
# # #                     continue
# # #                 if sent_idx >= 0 and sent_idx < len(row):
# # #                     sent_status = row[sent_idx].strip().lower()
# # #                     if sent_status in ("yes", "true", "sent", "[sent]"):
# # #                         continue
# # #                 contact = {
# # #                     "row_number":    row_idx,
# # #                     "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
# # #                     "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
# # #                     "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
# # #                     "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
# # #                     "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
# # #                     "email":         email,
# # #                     "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
# # #                 }
# # #                 contacts.append(contact)
# # #             except Exception as e:
# # #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# # #                 continue

# # #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send (starting from row {start_row})")
# # #         return contacts

# # #     except Exception as e:
# # #         log.error(f"[ERROR] Failed to read sheet: {e}")
# # #         import traceback
# # #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# # #         return []

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # SMTP - WITH CC AND FORMATTING
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# # #     """Send email with CC support and HTML signature"""
# # #     try:
# # #         msg = MIMEMultipart('alternative')
# # #         msg["From"]    = f"{sender['name']} <{sender['email']}>"
# # #         msg["To"]      = recipient_email
# # #         msg["Subject"] = subject

# # #         if cc_email:
# # #             msg["Cc"] = cc_email
# # #         if reply_to:
# # #             msg["Reply-To"] = reply_to

# # #         # Format body as HTML and inject proper signature
# # #         html_body = format_email_body(body, sender)
# # #         msg.attach(MIMEText(html_body, 'html'))

# # #         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
# # #             server.starttls()
# # #             server.login(sender["email"], sender["password"])
# # #             server.send_message(msg)

# # #         return True, None

# # #     except Exception as e:
# # #         return False, str(e)

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # MONGODB
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def get_mongodb():
# # #     if not MONGODB_AVAILABLE:
# # #         return None
# # #     try:
# # #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# # #         client.admin.command("ping")
# # #         return client[MONGO_DB]
# # #     except Exception as e:
# # #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# # #         return None

# # # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# # #     if db is None:
# # #         return
# # #     try:
# # #         doc = {
# # #             "timestamp":     datetime.now(timezone.utc),
# # #             "contact_name":  contact["name"],
# # #             "contact_email": contact["email"],
# # #             "company":       contact["company"],
# # #             "sender_name":   sender["name"],
# # #             "sender_email":  sender["email"],
# # #             "cc_email":      cc_email,
# # #             "subject":       subject[:100],
# # #             "status":        "sent" if success else "failed",
# # #             "error":         error,
# # #             "sheet_row":     contact["row_number"]
# # #         }
# # #         db.google_sheet_emails.insert_one(doc)
# # #     except Exception as e:
# # #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # MARK SENT
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def mark_sent_in_sheet(worksheet, row_number, success):
# # #     try:
# # #         headers = worksheet.row_values(3)
# # #         if "Sent" in headers:
# # #             sent_col = headers.index("Sent") + 1
# # #             status = "[SENT]" if success else "[FAILED]"
# # #             worksheet.update_cell(row_number, sent_col, status)
# # #     except Exception as e:
# # #         log.warning(f"[WARNING] Could not mark in sheet: {str(e)[:60]}")

# # # # ═══════════════════════════════════════════════════════════════════════════════
# # # # MAIN
# # # # ═══════════════════════════════════════════════════════════════════════════════

# # # def main():
# # #     log.info("\n" + "="*70)
# # #     log.info("[START] GOOGLE SHEET EMAIL SENDER - WITH INDIVIDUAL CC EMAILS")
# # #     log.info("="*70 + "\n")

# # #     gc = authenticate_google_sheets()
# # #     if gc is None:
# # #         log.error("[ERROR] Cannot proceed without Google Sheets")
# # #         return

# # #     db = get_mongodb()
# # #     if db is not None:
# # #         log.info("[OK] MongoDB connected")
# # #     else:
# # #         log.warning("[WARNING] MongoDB unavailable")

# # #     # Read contacts starting from START_ROW
# # #     contacts = read_contacts_from_sheet(gc, start_row=START_ROW)
# # #     if not contacts:
# # #         log.error("[ERROR] No contacts to send")
# # #         return

# # #     try:
# # #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# # #         worksheet   = spreadsheet.worksheet(SHEET_TAB)
# # #     except Exception as e:
# # #         log.warning(f"[WARNING] Could not open worksheet for updates: {str(e)[:60]}")
# # #         worksheet = None

# # #     log.info("\n" + "="*70)
# # #     log.info("[STATS] SENDING CONFIGURATION")
# # #     log.info("="*70)
# # #     log.info(f"Starting row:     {START_ROW}")
# # #     log.info(f"Total contacts:   {len(contacts)}")
# # #     log.info(f"Batch size:       {BATCH_SIZE} email(s)")
# # #     log.info(f"Batch interval:   {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# # #     log.info(f"\nCC EMAILS BY SENDER:")
# # #     for s in SENDER_ACCOUNTS:
# # #         log.info(f"  {s['name']:12} → {s['cc_email']}")
# # #     log.info(f"\nSignature format: Name / Consultant / websites (auto-appended)")
# # #     log.info(f"Placeholder replacement: Smart detection of [Company], [Hiring Manager's Name], [Job Title]")
# # #     total_hours = (len(contacts) * BATCH_INTERVAL_SECONDS) / 3600
# # #     log.info(f"Estimated time:   {total_hours:.1f} hours ({total_hours/24:.1f} days)")
# # #     log.info("="*70 + "\n")

# # #     sender_index = 0
# # #     sent_count   = 0
# # #     failed_count = 0

# # #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# # #         batch = contacts[batch_start:batch_start + BATCH_SIZE]

# # #         for contact in batch:
# # #             try:
# # #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# # #                 sender_index += 1

# # #                 raw_body = contact["outreach_email"]

# # #                 extracted_subject = extract_subject(raw_body)
# # #                 subject = extracted_subject if extracted_subject else (
# # #                     raw_body.split("\n")[0] if raw_body else "Security Opportunity"
# # #                 )

# # #                 subject, body = personalize_email(subject, raw_body, contact, sender)

# # #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# # #                 log.info(f"        From:    {sender['name']}")
# # #                 log.info(f"        Company: {contact['company']}")
# # #                 log.info(f"        CC:      {sender['cc_email']}")
# # #                 log.info(f"        Subject: {subject[:50]}...")

# # #                 success, error = send_email(
# # #                     sender,
# # #                     contact["email"],
# # #                     subject,
# # #                     body,
# # #                     sender["reply_to"],
# # #                     cc_email=sender["cc_email"]
# # #                 )

# # #                 if success:
# # #                     log.info(f"        Status:  [OK] SENT")
# # #                     sent_count += 1
# # #                     if worksheet:
# # #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# # #                 else:
# # #                     log.error(f"        Status:  [FAILED] {error[:60]}")
# # #                     failed_count += 1
# # #                     if worksheet:
# # #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)

# # #                 if db is not None:
# # #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

# # #             except Exception as e:
# # #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# # #                 failed_count += 1

# # #         if batch_start + BATCH_SIZE < len(contacts):
# # #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# # #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next... ({remaining} remaining)")
# # #             time.sleep(BATCH_INTERVAL_SECONDS)

# # #     log.info("\n" + "="*70)
# # #     log.info("[COMPLETE] ALL EMAILS PROCESSED")
# # #     log.info("="*70)
# # #     log.info(f"[RESULT] Sent:   {sent_count}")
# # #     log.info(f"[RESULT] Failed: {failed_count}")
# # #     log.info(f"[RESULT] Total:  {sent_count + failed_count}")
# # #     if sent_count + failed_count > 0:
# # #         rate = (sent_count / (sent_count + failed_count)) * 100
# # #         log.info(f"[RESULT] Success Rate: {rate:.1f}%")
# # #     log.info("="*70 + "\n")

# # # if __name__ == "__main__":
# # #     main()























# # #!/usr/bin/env python
# # # -*- coding: utf-8 -*-
# # # ═══════════════════════════════════════════════════════════════════════════════
# # # google_sheet_email_sender.py - WITH DIFFERENT CC FOR EACH SENDER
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

# # MONGO_URI = os.getenv("MONGO_URI")
# # MONGO_DB = os.getenv("MONGO_DB", "secureitlab_job_pipeline")

# # SMTP_SERVER = "mail.secureitlab.org"
# # SMTP_PORT = 587

# # BATCH_SIZE = 1
# # BATCH_INTERVAL_SECONDS = 300

# # # START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# # # Header is row 3, so data starts at row 4
# # START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

# # # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# # SENDER_ACCOUNTS = [
# #     {
# #         "name": "Ashish Sharma",
# #         "email": "ashish.sharma@secureitlab.org",
# #         "reply_to": "ashish@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_1"),
# #         "cc_email": "nehaalapati2005@gmail.com"
# #     },
# #     {
# #         "name": "Yash Rohatgi",
# #         "email": "yash@secureitlab.org",
# #         "reply_to": "yash.rohatgi@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_2"),
# #         "cc_email": "yash.rohatgi@secureitlabservices.com"
# #     },
# #     {
# #         "name": "Abdu Nafih",
# #         "email": "abdu.nafih@secureitlab.org",
# #         "reply_to": "abdu.nafih@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_3"),
# #         "cc_email": "abdu.nafih@secureitlabservices.com"
# #     },
# #     {
# #         "name": "Subeer",
# #         "email": "subeer@secureitlab.org",
# #         "reply_to": "subeer@secureitlabservices.com",
# #         "password": os.getenv("EMAIL_PASSWORD_4"),
# #         "cc_email": "subeer@secureitlabservices.com"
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

# # def build_signature(sender):
# #     """
# #     Build a proper HTML signature block:
# #         <Sender Name>
# #         Consultant
# #         secureitlab.com | secureitlabservices.com
# #     Each item on its own line, no inline joining.
# #     """
# #     name = sender["name"]
# #     signature_html = (
# #         '<br>'
# #         '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
# #         f'<strong>{name}</strong><br>'
# #         'Consultant<br>'
# #         '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
# #         ' | '
# #         '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
# #         '</div>'
# #     )
# #     return signature_html


# # def format_email_body(raw_body, sender):
# #     """
# #     Automatically format email body for professional presentation.
# #     - Removes Subject line from body
# #     - Removes ALL sign-off blocks (Best/Kind regards, SecureITLab, contact info, etc.)
# #     - Converts paragraphs to HTML
# #     - Appends a clean HTML signature
# #     """

# #     # Step 1: Remove "Subject: ..." line
# #     lines = raw_body.split('\n')
# #     body_lines = []
# #     for line in lines:
# #         if line.strip().lower().startswith('subject:'):
# #             continue
# #         body_lines.append(line)

# #     body = '\n'.join(body_lines).strip()

# #     # Step 2: Remove sign-offs ONLY FROM THE END OF THE EMAIL
# #     # Work backwards from the end to remove trailing sign-off lines
# #     # This preserves content in the middle of the email
# #     lines = body.split('\n')
    
# #     # Remove empty lines from the end first
# #     while lines and lines[-1].strip() == '':
# #         lines.pop()
    
# #     # Remove sign-off lines from the end (work backwards)
# #     # Stop when we hit a line that's actual content (not a sign-off)
# #     sign_off_indicators = [
# #         'best',
# #         'regards',
# #         'sincerely',
# #         'cheers',
# #         'warm regards',
# #         'kind regards',
# #         'secureitlab',
# #         'consultant',
# #         'contact information',
# #         'your contact',
# #     ]
    
# #     # Check if last lines are sign-offs and remove them
# #     while lines:
# #         last_line = lines[-1].strip().lower()
        
# #         # Check if it's a sign-off line
# #         is_signoff = False
# #         for indicator in sign_off_indicators:
# #             if indicator in last_line:
# #                 is_signoff = True
# #                 break
        
# #         # Also check for website links pattern (secureitlab.com | secureitlabservices.com)
# #         if '.com' in last_line and '|' in last_line:
# #             is_signoff = True
        
# #         # Check for bracketed placeholders like [Your Contact Information]
# #         if re.match(r'^\[.*\]$', last_line):
# #             is_signoff = True
        
# #         # Check if it's just the sender name
# #         if last_line == sender["name"].lower():
# #             is_signoff = True
        
# #         # If it's a sign-off, remove it and continue
# #         if is_signoff:
# #             lines.pop()
# #         else:
# #             # Stop removing - we've hit real content
# #             break
    
# #     body = '\n'.join(lines).strip()

# #     # Step 3: Clean up excess spacing
# #     body = re.sub(r'\n\s*\n+', '\n\n', body)  # Multiple blank lines → single blank line
# #     body = re.sub(r'  +', ' ', body)  # Multiple spaces → single space

# #     # Step 4: Convert to HTML paragraphs
# #     paragraphs = body.split('\n\n')
# #     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

# #     for para in paragraphs:
# #         para = para.strip()
# #         if para:
# #             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

# #     # Step 5: Append formatted signature (clean HTML signature replaces all sign-offs)
# #     html_body += build_signature(sender)
# #     html_body += '\n</body></html>'

# #     return html_body


# # def extract_subject(raw_body):
# #     """Extract subject from email body if it starts with 'Subject:'"""
# #     for line in raw_body.split('\n'):
# #         if line.strip().lower().startswith('subject:'):
# #             return line.split(':', 1)[1].strip()
# #     return None

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # EMAIL PERSONALIZATION - SMART PLACEHOLDER REPLACEMENT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def personalize_email(subject, body, contact, sender):
# #     """
# #     Replace placeholders intelligently:
    
# #     EXACT MATCHES:
# #     - [Hiring Manager's Name] / [Hiring Manager Name] → contact name
# #     - [Company] / [Company Name] → contact company
# #     - [Your Name] → sender name
# #     - [Your Position] → "Consultant"
# #     - [Your Title] / [Your Job Title] → contact job title
    
# #     SMART MATCHES (contains job/title/role/position):
# #     - [specific job title] → contact job title
# #     - [job role] → contact job title
# #     - Any bracket with job/title/role → contact job title
# #     """
    
# #     # Define standard exact replacements
# #     replacements = {
# #         "[Hiring Manager's Name]": contact["name"],
# #         "[Hiring Manager Name]": contact["name"],
# #         "[Your Name]": sender["name"],
# #         "[Your Position]": "Consultant",
# #         "[Your Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# #         "[Your Job Title]": contact["title"] if contact["title"] else "Cybersecurity Professional",
# #         "[Company]": contact["company"],
# #         "[Company Name]": contact["company"],
# #     }
    
# #     # Default job title fallback
# #     default_job_title = contact["title"] if contact["title"] else "Cybersecurity Professional"
    
# #     # Pattern to find bracketed text containing job/title/role/position keywords
# #     bracket_pattern = r'\[([^\]]*(?:job|title|role|position)[^\]]*)\]'
    
# #     # ===== REPLACE SUBJECT =====
# #     for key, value in replacements.items():
# #         subject = subject.replace(key, value)
    
# #     # Smart replacement for job title brackets in subject
# #     subject = re.sub(
# #         bracket_pattern,
# #         default_job_title,
# #         subject,
# #         flags=re.IGNORECASE
# #     )
    
# #     # ===== REPLACE BODY =====
# #     for key, value in replacements.items():
# #         body = body.replace(key, value)
    
# #     # Smart replacement for job title brackets in body
# #     body = re.sub(
# #         bracket_pattern,
# #         default_job_title,
# #         body,
# #         flags=re.IGNORECASE
# #     )
    
# #     return subject, body

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # GOOGLE SHEETS
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def authenticate_google_sheets():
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

# # def read_contacts_from_sheet(gc, start_row=4):
# #     """
# #     Read contacts from Google Sheet starting from a specific row.
# #     start_row: sheet row number (4 = first data row after header in row 3)
# #     """
# #     try:
# #         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
# #         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
# #         log.info(f"[INFO] Starting from row: {start_row}")

# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet = spreadsheet.worksheet(SHEET_TAB)
# #         all_values = worksheet.get_all_values()

# #         if not all_values or len(all_values) < 3:
# #             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
# #             return []

# #         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
# #         headers = all_values[2]  # Row 3 (index 2)
# #         log.info(f"[INFO] Columns found: {headers}")

# #         contacts = []
# #         try:
# #             job_role_idx  = headers.index("Job Role")
# #             company_idx   = headers.index("Company")
# #             priority_idx  = headers.index("Priority")
# #             name_idx      = headers.index("Name")
# #             title_idx     = headers.index("Title / Role")
# #             email_idx     = headers.index("Contact Email")
# #             outreach_idx  = headers.index("Outreach Email (Agent)")
# #             sent_idx      = headers.index("Sent") if "Sent" in headers else -1
# #         except ValueError as e:
# #             log.error(f"[ERROR] Required column not found: {e}")
# #             log.error(f"[ERROR] Available columns: {headers}")
# #             return []

# #         # Calculate starting index (start_row is 1-based, all_values is 0-based)
# #         start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
# #         for row_idx, row in enumerate(all_values[start_index:], start=start_row):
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
# #                     "row_number":    row_idx,
# #                     "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
# #                     "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
# #                     "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
# #                     "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
# #                     "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
# #                     "email":         email,
# #                     "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
# #                 }
# #                 contacts.append(contact)
# #             except Exception as e:
# #                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
# #                 continue

# #         log.info(f"[OK] Loaded {len(contacts)} contacts ready to send (starting from row {start_row})")
# #         return contacts

# #     except Exception as e:
# #         log.error(f"[ERROR] Failed to read sheet: {e}")
# #         import traceback
# #         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
# #         return []

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # SMTP - WITH CC AND FORMATTING
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
# #     """Send email with CC support and HTML signature"""
# #     try:
# #         msg = MIMEMultipart('alternative')
# #         msg["From"]    = f"{sender['name']} <{sender['email']}>"
# #         msg["To"]      = recipient_email
# #         msg["Subject"] = subject

# #         if cc_email:
# #             msg["Cc"] = cc_email
# #         if reply_to:
# #             msg["Reply-To"] = reply_to

# #         # Format body as HTML and inject proper signature
# #         html_body = format_email_body(body, sender)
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
# #     if not MONGODB_AVAILABLE:
# #         return None
# #     try:
# #         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
# #         client.admin.command("ping")
# #         return client[MONGO_DB]
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
# #         return None

# # def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
# #     if db is None:
# #         return
# #     try:
# #         doc = {
# #             "timestamp":     datetime.now(timezone.utc),
# #             "contact_name":  contact["name"],
# #             "contact_email": contact["email"],
# #             "company":       contact["company"],
# #             "sender_name":   sender["name"],
# #             "sender_email":  sender["email"],
# #             "cc_email":      cc_email,
# #             "subject":       subject[:100],
# #             "status":        "sent" if success else "failed",
# #             "error":         error,
# #             "sheet_row":     contact["row_number"]
# #         }
# #         db.google_sheet_emails.insert_one(doc)
# #     except Exception as e:
# #         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MARK SENT
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def ensure_sent_column_exists(worksheet):
# #     """
# #     Check if 'Sent' column exists in row 3 (headers).
# #     If not, create it at the end.
# #     Returns: column_index (1-based) or None if failed
# #     """
# #     try:
# #         headers = worksheet.row_values(3)
        
# #         # Check if "Sent" column already exists
# #         if "Sent" in headers:
# #             col_index = headers.index("Sent") + 1
# #             log.info(f"[OK] 'Sent' column found at column {col_index}")
# #             return col_index
        
# #         # If not, create it at the end
# #         next_col = len(headers) + 1
# #         log.info(f"[INFO] 'Sent' column not found. Creating at column {next_col}...")
        
# #         # Add header
# #         worksheet.update_cell(3, next_col, "Sent")
# #         log.info(f"[OK] Created 'Sent' column at column {next_col}")
        
# #         return next_col
        
# #     except Exception as e:
# #         log.error(f"[ERROR] Could not ensure Sent column: {str(e)[:60]}")
# #         return None


# # def mark_sent_in_sheet(worksheet, row_number, success, sent_col=None):
# #     """
# #     Mark a row as [SENT] or [FAILED] in the sheet.
# #     If sent_col is None, it will look for the column automatically.
# #     """
# #     try:
# #         if sent_col is None:
# #             # Try to find the Sent column
# #             headers = worksheet.row_values(3)
# #             if "Sent" in headers:
# #                 sent_col = headers.index("Sent") + 1
# #             else:
# #                 log.warning(f"[WARNING] Sent column not found for row {row_number}")
# #                 return
        
# #         status = "[SENT]" if success else "[FAILED]"
# #         worksheet.update_cell(row_number, sent_col, status)
# #         log.info(f"[OK] Marked row {row_number} as {status}")
        
# #     except Exception as e:
# #         log.warning(f"[WARNING] Could not mark row {row_number} in sheet: {str(e)[:60]}")

# # # ═══════════════════════════════════════════════════════════════════════════════
# # # MAIN
# # # ═══════════════════════════════════════════════════════════════════════════════

# # def send_batch_emails(contacts, gc, worksheet, db, sender_index=0):
# #     """
# #     Send emails for a batch of contacts.
# #     Returns: (sent_count, failed_count, updated_sender_index)
# #     """
# #     sent_count = 0
# #     failed_count = 0
    
# #     for batch_start in range(0, len(contacts), BATCH_SIZE):
# #         batch = contacts[batch_start:batch_start + BATCH_SIZE]

# #         for contact in batch:
# #             try:
# #                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
# #                 sender_index += 1

# #                 raw_body = contact["outreach_email"]

# #                 extracted_subject = extract_subject(raw_body)
# #                 subject = extracted_subject if extracted_subject else (
# #                     raw_body.split("\n")[0] if raw_body else "Security Opportunity"
# #                 )

# #                 subject, body = personalize_email(subject, raw_body, contact, sender)

# #                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
# #                 log.info(f"        From:    {sender['name']}")
# #                 log.info(f"        Company: {contact['company']}")
# #                 log.info(f"        CC:      {sender['cc_email']}")
# #                 log.info(f"        Subject: {subject[:50]}...")

# #                 success, error = send_email(
# #                     sender,
# #                     contact["email"],
# #                     subject,
# #                     body,
# #                     sender["reply_to"],
# #                     cc_email=sender["cc_email"]
# #                 )

# #                 if success:
# #                     log.info(f"        Status:  [OK] SENT")
# #                     sent_count += 1
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], True)
# #                 else:
# #                     log.error(f"        Status:  [FAILED] {error[:60]}")
# #                     failed_count += 1
# #                     if worksheet:
# #                         mark_sent_in_sheet(worksheet, contact["row_number"], False)

# #                 if db is not None:
# #                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

# #             except Exception as e:
# #                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
# #                 failed_count += 1

# #         # Wait between batches if there are more
# #         if batch_start + BATCH_SIZE < len(contacts):
# #             remaining = len(contacts) - (batch_start + BATCH_SIZE)
# #             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next email... ({remaining} remaining)")
# #             time.sleep(BATCH_INTERVAL_SECONDS)
    
# #     return sent_count, failed_count, sender_index


# # def main():
# #     log.info("\n" + "="*70)
# #     log.info("[START] GOOGLE SHEET EMAIL SENDER - CONTINUOUS MODE (24/7)")
# #     log.info("[MODE] Will check for new rows every hour")
# #     log.info("="*70 + "\n")

# #     gc = authenticate_google_sheets()
# #     if gc is None:
# #         log.error("[ERROR] Cannot proceed without Google Sheets")
# #         return

# #     db = get_mongodb()
# #     if db is not None:
# #         log.info("[OK] MongoDB connected")
# #     else:
# #         log.warning("[WARNING] MongoDB unavailable - will use sheet only")

# #     try:
# #         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
# #         worksheet   = spreadsheet.worksheet(SHEET_TAB)
# #     except Exception as e:
# #         log.error(f"[ERROR] Could not open worksheet: {str(e)[:60]}")
# #         return

# #     # ===== ENSURE "SENT" COLUMN EXISTS =====
# #     sent_col = ensure_sent_column_exists(worksheet)
# #     if sent_col is None:
# #         log.warning("[WARNING] Could not ensure Sent column exists. Continuing anyway...")

# #     log.info("\n" + "="*70)
# #     log.info("[CONFIG] CONTINUOUS EMAIL SENDING")
# #     log.info("="*70)
# #     log.info(f"Starting row:         {START_ROW}")
# #     log.info(f"Check interval:       Every 1 hour")
# #     log.info(f"Batch size:           {BATCH_SIZE} email(s)")
# #     log.info(f"Wait between emails:  {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
# #     log.info(f"\nCC EMAILS BY SENDER:")
# #     for s in SENDER_ACCOUNTS:
# #         log.info(f"  {s['name']:12} → {s['cc_email']}")
# #     log.info(f"\nMode: CONTINUOUS (will run forever)")
# #     log.info(f"Skip rows marked as: [SENT], [FAILED]")
# #     log.info("="*70 + "\n")

# #     sender_index = 0
# #     session_sent_count = 0
# #     session_failed_count = 0
# #     check_count = 0

# #     # ===== CONTINUOUS LOOP =====
# #     while True:
# #         check_count += 1
# #         current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
# #         log.info("\n" + "="*70)
# #         log.info(f"[CHECK #{check_count}] {current_time}")
# #         log.info("="*70)
        
# #         try:
# #             # Read all contacts from START_ROW onwards
# #             # Automatically skips rows marked as [SENT] or [FAILED]
# #             contacts = read_contacts_from_sheet(gc, start_row=START_ROW)
            
# #             if not contacts:
# #                 log.info("[INFO] No unsent contacts found")
# #                 log.info(f"[INFO] Waiting... Next check in 1 hour")
# #                 log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
# #                 next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
# #                 log.info(f"[TIME] Next check: {next_check}\n")
# #                 time.sleep(3600)  # Wait 1 hour
# #                 continue
            
# #             log.info(f"\n[FOUND] {len(contacts)} unsent contact(s) to process")
# #             log.info(f"[PROCESSING] Sending emails...\n")
            
# #             # Send emails for all unsent contacts
# #             sent, failed, sender_index = send_batch_emails(contacts, gc, worksheet, db, sender_index)
            
# #             session_sent_count += sent
# #             session_failed_count += failed
            
# #             # Log session stats
# #             log.info("\n" + "="*70)
# #             log.info(f"[BATCH COMPLETE] Check #{check_count} Summary")
# #             log.info("="*70)
# #             log.info(f"[THIS BATCH] Sent:   {sent}")
# #             log.info(f"[THIS BATCH] Failed: {failed}")
# #             log.info(f"[SESSION]   Sent:   {session_sent_count}")
# #             log.info(f"[SESSION]   Failed: {session_failed_count}")
# #             if sent + failed > 0:
# #                 rate = (sent / (sent + failed)) * 100
# #                 log.info(f"[BATCH RATE] {rate:.1f}% success")
# #             log.info("="*70)
            
# #             # All emails sent for this check, wait for next hour
# #             log.info(f"\n[WAITING] All emails sent. Next check in 1 hour...")
# #             log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
# #             next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
# #             log.info(f"[TIME] Next check: {next_check}\n")
            
# #             time.sleep(3600)  # Wait 1 hour before checking again
            
# #         except Exception as e:
# #             log.error(f"[ERROR] Unexpected error in main loop: {str(e)[:100]}")
# #             log.error(f"[RETRY] Will retry in 1 hour...")
# #             time.sleep(3600)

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

# # START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# # Header is row 3, so data starts at row 4
# START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

# # SENDER ACCOUNTS WITH INDIVIDUAL CC EMAILS
# SENDER_ACCOUNTS = [
#     {
#         "name": "Ashish Sharma",
#         "email": "ashish.sharma@secureitlab.org",
#         "reply_to": "ashish@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_1"),
#         "cc_email": "nehaalapati2005@gmail.com"
#     },
#     {
#         "name": "Yash Rohatgi",
#         "email": "yash@secureitlab.org",
#         "reply_to": "yash.rohatgi@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_2"),
#         "cc_email": "yash.rohatgi@secureitlabservices.com"
#     },
#     {
#         "name": "Abdu Nafih",
#         "email": "abdu.nafih@secureitlab.org",
#         "reply_to": "abdu.nafih@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_3"),
#         "cc_email": "abdu.nafih@secureitlabservices.com"
#     },
#     {
#         "name": "Subeer",
#         "email": "subeer@secureitlab.org",
#         "reply_to": "subeer@secureitlabservices.com",
#         "password": os.getenv("EMAIL_PASSWORD_4"),
#         "cc_email": "subeer@secureitlabservices.com"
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

# def build_signature(sender):
#     """
#     Build a proper HTML signature block:
#         <Sender Name>
#         Consultant
#         secureitlab.com | secureitlabservices.com
#     Each item on its own line, no inline joining.
#     """
#     name = sender["name"]
#     signature_html = (
#         '<br>'
#         '<div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.8;">'
#         f'<strong>{name}</strong><br>'
#         'Consultant<br>'
#         '<a href="https://secureitlab.com" style="color: #0066cc; text-decoration: none;">secureitlab.com</a>'
#         ' | '
#         '<a href="https://secureitlabservices.com" style="color: #0066cc; text-decoration: none;">secureitlabservices.com</a>'
#         '</div>'
#     )
#     return signature_html


# def format_email_body(raw_body, sender):
#     """
#     Automatically format email body for professional presentation.
#     - Removes Subject line from body
#     - Removes ALL sign-off blocks (Best/Kind regards, SecureITLab, contact info, etc.)
#     - Converts paragraphs to HTML
#     - Appends a clean HTML signature
#     """

#     # Step 1: Remove "Subject: ..." line
#     lines = raw_body.split('\n')
#     body_lines = []
#     for line in lines:
#         if line.strip().lower().startswith('subject:'):
#             continue
#         body_lines.append(line)

#     body = '\n'.join(body_lines).strip()

#     # Step 2: Remove sign-offs ONLY FROM THE END OF THE EMAIL
#     # Work backwards from the end to remove trailing sign-off lines
#     # This preserves content in the middle of the email
#     lines = body.split('\n')
    
#     # Remove empty lines from the end first
#     while lines and lines[-1].strip() == '':
#         lines.pop()
    
#     # Remove sign-off lines from the end (work backwards)
#     # Stop when we hit a line that's actual content (not a sign-off)
#     sign_off_indicators = [
#         'best',
#         'regards',
#         'sincerely',
#         'cheers',
#         'warm regards',
#         'kind regards',
#         'secureitlab',
#         'consultant',
#         'contact information',
#         'your contact',
#     ]
    
#     # Check if last lines are sign-offs and remove them
#     while lines:
#         last_line = lines[-1].strip().lower()
        
#         # Check if it's a sign-off line
#         is_signoff = False
#         for indicator in sign_off_indicators:
#             if indicator in last_line:
#                 is_signoff = True
#                 break
        
#         # Also check for website links pattern (secureitlab.com | secureitlabservices.com)
#         if '.com' in last_line and '|' in last_line:
#             is_signoff = True
        
#         # Check for bracketed placeholders like [Your Contact Information]
#         if re.match(r'^\[.*\]$', last_line):
#             is_signoff = True
        
#         # Check if it's just the sender name
#         if last_line == sender["name"].lower():
#             is_signoff = True
        
#         # If it's a sign-off, remove it and continue
#         if is_signoff:
#             lines.pop()
#         else:
#             # Stop removing - we've hit real content
#             break
    
#     body = '\n'.join(lines).strip()

#     # Step 3: Clean up excess spacing
#     body = re.sub(r'\n\s*\n+', '\n\n', body)  # Multiple blank lines → single blank line
#     body = re.sub(r'  +', ' ', body)  # Multiple spaces → single space

#     # Step 4: Convert to HTML paragraphs
#     paragraphs = body.split('\n\n')
#     html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

#     for para in paragraphs:
#         para = para.strip()
#         if para:
#             html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

#     # Step 5: Append formatted signature (clean HTML signature replaces all sign-offs)
#     html_body += build_signature(sender)
#     html_body += '\n</body></html>'

#     return html_body


# def extract_subject(raw_body):
#     """Extract subject from email body if it starts with 'Subject:'"""
#     for line in raw_body.split('\n'):
#         if line.strip().lower().startswith('subject:'):
#             return line.split(':', 1)[1].strip()
#     return None

# # ═══════════════════════════════════════════════════════════════════════════════
# # EMAIL PERSONALIZATION - SMART PLACEHOLDER REPLACEMENT
# # ═══════════════════════════════════════════════════════════════════════════════

# def personalize_email(subject, body, contact, sender):
#     """
#     Replace placeholders intelligently:
    
#     EXACT MATCHES:
#     - [Hiring Manager's Name] / [Hiring Manager Name] → contact name
#     - [Company] / [Company Name] → contact company
#     - [Your Name] → sender name
#     - [Your Position] → "Consultant"
#     - [Your Title] / [Your Job Title] → contact job title
    
#     SMART MATCHES (contains job/title/role/position):
#     - [specific job title] → contact job title
#     - [job role] → contact job title
#     - Any bracket with job/title/role → contact job title
#     """
    
#     # Define standard exact replacements
#     replacements = {
#         "[Hiring Manager's Name]": contact["name"],
#         "[Hiring Manager Name]": contact["name"],
#         "[Your Name]": sender["name"],
#         "[Your Position]": "Consultant",
#         "[Your Title]": contact["job_role"] if contact["job_role"] else "Cybersecurity Professional",  # ← USE job_role
#         "[Your Job Title]":  contact["job_role"] if contact["job_role"] else "Cybersecurity Professional",  # ← USE job_role
#         "[Company]": contact["company"],
#         "[Company Name]": contact["company"],
#     }
    
#     # Default job title fallback
#     default_job_title =  contact["job_role"] if contact["job_role"] else "Cybersecurity Professional"  # ← USE job_role
#     # Pattern to find bracketed text containing job/title/role/position keywords
#     bracket_pattern = r'\[([^\]]*(?:job|title|role|position)[^\]]*)\]'
    
#     # ===== REPLACE SUBJECT =====
#     for key, value in replacements.items():
#         subject = subject.replace(key, value)
    
#     # Smart replacement for job title brackets in subject
#     subject = re.sub(
#         bracket_pattern,
#         default_job_title,
#         subject,
#         flags=re.IGNORECASE
#     )
    
#     # ===== REPLACE BODY =====
#     for key, value in replacements.items():
#         body = body.replace(key, value)
    
#     # Smart replacement for job title brackets in body
#     body = re.sub(
#         bracket_pattern,
#         default_job_title,
#         body,
#         flags=re.IGNORECASE
#     )
    
#     return subject, body

# # ═══════════════════════════════════════════════════════════════════════════════
# # GOOGLE SHEETS
# # ═══════════════════════════════════════════════════════════════════════════════

# def authenticate_google_sheets():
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

# def was_row_sent(db, row_number):
#     """
#     Check if a row was already sent using MongoDB.
#     Returns: True if sent, False if not sent
#     """
#     if db is None:
#         return False
    
#     try:
#         result = db.google_sheet_emails.find_one({
#             "sheet_row": row_number,
#             "status": "sent"
#         })
#         return result is not None
#     except Exception as e:
#         log.warning(f"[WARNING] Could not check MongoDB for row {row_number}: {str(e)[:60]}")
#         return False


# def read_contacts_from_sheet(gc, db, start_row=4):
#     """
#     Read contacts from Google Sheet starting from a specific row.
#     Uses MongoDB to skip already-sent rows.
#     start_row: sheet row number (4 = first data row after header in row 3)
#     """
#     try:
#         log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
#         log.info(f"[INFO] Opening tab: {SHEET_TAB}")
#         log.info(f"[INFO] Starting from row: {start_row}")

#         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
#         worksheet = spreadsheet.worksheet(SHEET_TAB)
#         all_values = worksheet.get_all_values()

#         if not all_values or len(all_values) < 3:
#             log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
#             return []

#         log.info(f"[INFO] Sheet has {len(all_values)} rows total")
#         headers = all_values[2]  # Row 3 (index 2)
#         log.info(f"[INFO] Columns found: {headers}")

#         contacts = []
#         try:
#             job_role_idx  = headers.index("Job Role")
#             company_idx   = headers.index("Company")
#             priority_idx  = headers.index("Priority")
#             name_idx      = headers.index("Name")
#             title_idx     = headers.index("Title / Role")
#             email_idx     = headers.index("Contact Email")
#             outreach_idx  = headers.index("Outreach Email (Agent)")
#         except ValueError as e:
#             log.error(f"[ERROR] Required column not found: {e}")
#             log.error(f"[ERROR] Available columns: {headers}")
#             return []

#         # Calculate starting index (start_row is 1-based, all_values is 0-based)
#         start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
#         skipped_count = 0
#         for row_idx, row in enumerate(all_values[start_index:], start=start_row):
#             try:
#                 if len(row) < max(email_idx, outreach_idx) + 1:
#                     continue
#                 email = row[email_idx].strip() if email_idx < len(row) else ""
#                 if not email or "@" not in email:
#                     continue
                
#                 # CHECK MONGODB: Skip if already sent
#                 if was_row_sent(db, row_idx):
#                     skipped_count += 1
#                     continue
                
#                 contact = {
#                     "row_number":    row_idx,
#                     "job_role":      row[job_role_idx].strip()  if job_role_idx  < len(row) else "",
#                     "company":       row[company_idx].strip()   if company_idx   < len(row) else "",
#                     "priority":      row[priority_idx].strip()  if priority_idx  < len(row) else "",
#                     "name":          row[name_idx].strip()      if name_idx      < len(row) else "",
#                     "title":         row[title_idx].strip()     if title_idx     < len(row) else "",
#                     "email":         email,
#                     "outreach_email": row[outreach_idx].strip() if outreach_idx  < len(row) else ""
#                 }
#                 contacts.append(contact)
#             except Exception as e:
#                 log.warning(f"[SKIP] Row {row_idx}: {str(e)[:60]}")
#                 continue

#         log.info(f"[OK] Loaded {len(contacts)} new contacts to send (skipped {skipped_count} already sent)")
#         return contacts

#     except Exception as e:
#         log.error(f"[ERROR] Failed to read sheet: {e}")
#         import traceback
#         log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
#         return []

# # ═══════════════════════════════════════════════════════════════════════════════
# # SMTP - WITH CC AND FORMATTING
# # ═══════════════════════════════════════════════════════════════════════════════

# def send_email(sender, recipient_email, subject, body, reply_to, cc_email=None):
#     """Send email with CC support and HTML signature"""
#     try:
#         msg = MIMEMultipart('alternative')
#         msg["From"]    = f"{sender['name']} <{sender['email']}>"
#         msg["To"]      = recipient_email
#         msg["Subject"] = subject

#         if cc_email:
#             msg["Cc"] = cc_email
#         if reply_to:
#             msg["Reply-To"] = reply_to

#         # Format body as HTML and inject proper signature
#         html_body = format_email_body(body, sender)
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
#     if not MONGODB_AVAILABLE:
#         return None
#     try:
#         client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
#         client.admin.command("ping")
#         return client[MONGO_DB]
#     except Exception as e:
#         log.warning(f"[WARNING] MongoDB unavailable: {str(e)[:60]}")
#         return None

# def log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=None):
#     if db is None:
#         return
#     try:
#         doc = {
#             "timestamp":     datetime.now(timezone.utc),
#             "contact_name":  contact["name"],
#             "contact_email": contact["email"],
#             "company":       contact["company"],
#             "sender_name":   sender["name"],
#             "sender_email":  sender["email"],
#             "cc_email":      cc_email,
#             "subject":       subject[:100],
#             "status":        "sent" if success else "failed",
#             "error":         error,
#             "sheet_row":     contact["row_number"]
#         }
#         db.google_sheet_emails.insert_one(doc)
#     except Exception as e:
#         log.warning(f"[WARNING] MongoDB log failed: {str(e)[:60]}")

# # ═══════════════════════════════════════════════════════════════════════════════
# # MARK SENT
# # ═══════════════════════════════════════════════════════════════════════════════

# def ensure_sent_column_exists(worksheet):
#     """
#     Check if 'Sent' column exists in row 3 (headers).
#     If not, create it at the end.
#     Returns: column_index (1-based) or None if failed
#     """
#     try:
#         headers = worksheet.row_values(3)
        
#         # Check if "Sent" column already exists
#         if "Sent" in headers:
#             col_index = headers.index("Sent") + 1
#             log.info(f"[OK] 'Sent' column found at column {col_index}")
#             return col_index
        
#         # If not, create it at the end
#         next_col = len(headers) + 1
#         log.info(f"[INFO] 'Sent' column not found. Creating at column {next_col}...")
        
#         # Add header
#         worksheet.update_cell(3, next_col, "Sent")
#         log.info(f"[OK] Created 'Sent' column at column {next_col}")
        
#         return next_col
        
#     except Exception as e:
#         log.error(f"[ERROR] Could not ensure Sent column: {str(e)[:60]}")
#         return None


# def mark_sent_in_sheet(worksheet, row_number, success, sent_col=None):
#     """
#     Mark a row as [SENT] or [FAILED] in the sheet.
#     If sent_col is None, it will look for the column automatically.
#     """
#     try:
#         if sent_col is None:
#             # Try to find the Sent column
#             headers = worksheet.row_values(3)
#             if "Sent" in headers:
#                 sent_col = headers.index("Sent") + 1
#             else:
#                 log.warning(f"[WARNING] Sent column not found for row {row_number}")
#                 return
        
#         status = "[SENT]" if success else "[FAILED]"
#         worksheet.update_cell(row_number, sent_col, status)
#         log.info(f"[OK] Marked row {row_number} as {status}")
        
#     except Exception as e:
#         log.warning(f"[WARNING] Could not mark row {row_number} in sheet: {str(e)[:60]}")

# # ═══════════════════════════════════════════════════════════════════════════════
# # MAIN
# # ═══════════════════════════════════════════════════════════════════════════════

# def send_batch_emails(contacts, gc, worksheet, db, sender_index=0):
#     """
#     Send emails for a batch of contacts.
#     Returns: (sent_count, failed_count, updated_sender_index)
#     """
#     sent_count = 0
#     failed_count = 0
    
#     for batch_start in range(0, len(contacts), BATCH_SIZE):
#         batch = contacts[batch_start:batch_start + BATCH_SIZE]

#         for contact in batch:
#             try:
#                 sender = SENDER_ACCOUNTS[sender_index % len(SENDER_ACCOUNTS)]
#                 sender_index += 1

#                 raw_body = contact["outreach_email"]

#                 extracted_subject = extract_subject(raw_body)
#                 subject = extracted_subject if extracted_subject else (
#                     raw_body.split("\n")[0] if raw_body else "Security Opportunity"
#                 )

#                 subject, body = personalize_email(subject, raw_body, contact, sender)

#                 log.info(f"\n[EMAIL] Sending to: {contact['name']} <{contact['email']}>")
#                 log.info(f"        From:    {sender['name']}")
#                 log.info(f"        Company: {contact['company']}")
#                 log.info(f"        CC:      {sender['cc_email']}")
#                 log.info(f"        Subject: {subject[:50]}...")

#                 success, error = send_email(
#                     sender,
#                     contact["email"],
#                     subject,
#                     body,
#                     sender["reply_to"],
#                     cc_email=sender["cc_email"]
#                 )

#                 if success:
#                     log.info(f"        Status:  [OK] SENT")
#                     sent_count += 1
#                 else:
#                     log.error(f"        Status:  [FAILED] {error[:60]}")
#                     failed_count += 1

#                 if db is not None:
#                     log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

#             except Exception as e:
#                 log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
#                 failed_count += 1

#         # Wait between batches if there are more
#         if batch_start + BATCH_SIZE < len(contacts):
#             remaining = len(contacts) - (batch_start + BATCH_SIZE)
#             log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next email... ({remaining} remaining)")
#             time.sleep(BATCH_INTERVAL_SECONDS)
    
#     return sent_count, failed_count, sender_index


# def main():
#     log.info("\n" + "="*70)
#     log.info("[START] GOOGLE SHEET EMAIL SENDER - CONTINUOUS MODE (24/7)")
#     log.info("[MODE] Will check for new rows every hour")
#     log.info("="*70 + "\n")

#     gc = authenticate_google_sheets()
#     if gc is None:
#         log.error("[ERROR] Cannot proceed without Google Sheets")
#         return

#     db = get_mongodb()
#     if db is not None:
#         log.info("[OK] MongoDB connected")
#     else:
#         log.warning("[WARNING] MongoDB unavailable - will use sheet only")

#     try:
#         spreadsheet = gc.open(GOOGLE_SHEET_NAME)
#         worksheet   = spreadsheet.worksheet(SHEET_TAB)
#     except Exception as e:
#         log.error(f"[ERROR] Could not open worksheet: {str(e)[:60]}")
#         return

#     log.info("\n" + "="*70)
#     log.info("[CONFIG] CONTINUOUS EMAIL SENDING")
#     log.info("="*70)
#     log.info(f"Starting row:         {START_ROW}")
#     log.info(f"Check interval:       Every 1 hour")
#     log.info(f"Batch size:           {BATCH_SIZE} email(s)")
#     log.info(f"Wait between emails:  {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
#     log.info(f"\nCC EMAILS BY SENDER:")
#     for s in SENDER_ACCOUNTS:
#         log.info(f"  {s['name']:12} → {s['cc_email']}")
#     log.info(f"\nMode: CONTINUOUS (will run forever)")
#     log.info(f"Tracking: MongoDB database (no sheet column needed)")
#     log.info(f"Skip rows: Already sent rows (checked in MongoDB)")
#     log.info("="*70 + "\n")

#     sender_index = 0
#     session_sent_count = 0
#     session_failed_count = 0
#     check_count = 0

#     # ===== CONTINUOUS LOOP =====
#     while True:
#         check_count += 1
#         current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
#         log.info("\n" + "="*70)
#         log.info(f"[CHECK #{check_count}] {current_time}")
#         log.info("="*70)
        
#         try:
#             # Read all contacts from START_ROW onwards
#             # Automatically skips rows marked as sent in MongoDB
#             contacts = read_contacts_from_sheet(gc, db, start_row=START_ROW)
            
#             if not contacts:
#                 log.info("[INFO] No unsent contacts found")
#                 log.info(f"[INFO] Waiting... Next check in 1 hour")
#                 log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#                 next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
#                 log.info(f"[TIME] Next check: {next_check}\n")
#                 time.sleep(3600)  # Wait 1 hour
#                 continue
            
#             log.info(f"\n[FOUND] {len(contacts)} unsent contact(s) to process")
#             log.info(f"[PROCESSING] Sending emails...\n")
            
#             # Send emails for all unsent contacts
#             sent, failed, sender_index = send_batch_emails(contacts, gc, worksheet, db, sender_index)
            
#             session_sent_count += sent
#             session_failed_count += failed
            
#             # Log session stats
#             log.info("\n" + "="*70)
#             log.info(f"[BATCH COMPLETE] Check #{check_count} Summary")
#             log.info("="*70)
#             log.info(f"[THIS BATCH] Sent:   {sent}")
#             log.info(f"[THIS BATCH] Failed: {failed}")
#             log.info(f"[SESSION]   Sent:   {session_sent_count}")
#             log.info(f"[SESSION]   Failed: {session_failed_count}")
#             if sent + failed > 0:
#                 rate = (sent / (sent + failed)) * 100
#                 log.info(f"[BATCH RATE] {rate:.1f}% success")
#             log.info("="*70)
            
#             # All emails sent for this check, wait for next hour
#             log.info(f"\n[WAITING] All emails sent. Next check in 1 hour...")
#             log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#             next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
#             log.info(f"[TIME] Next check: {next_check}\n")
            
#             time.sleep(3600)  # Wait 1 hour before checking again
            
#         except Exception as e:
#             log.error(f"[ERROR] Unexpected error in main loop: {str(e)[:100]}")
#             log.error(f"[RETRY] Will retry in 1 hour...")
#             time.sleep(3600)

# if __name__ == "__main__":
#     main()


































#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════════
# google_sheet_email_sender.py - WITH PARENT JOB ROW LOGIC FOR SCRAPED CONTACTS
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

# START FROM SPECIFIC ROW (row 4 = first data row, row 2500 = 2500th data row)
# Header is row 3, so data starts at row 4
START_ROW = 2883  # ← CHANGE THIS TO YOUR DESIRED STARTING ROW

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
    - Removes ALL sign-off blocks (Best/Kind regards, SecureITLab, contact info, etc.)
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

    # Step 2: Remove sign-offs ONLY FROM THE END OF THE EMAIL
    # Work backwards from the end to remove trailing sign-off lines
    # This preserves content in the middle of the email
    lines = body.split('\n')
    
    # Remove empty lines from the end first
    while lines and lines[-1].strip() == '':
        lines.pop()
    
    # Remove sign-off lines from the end (work backwards)
    # Stop when we hit a line that's actual content (not a sign-off)
    sign_off_indicators = [
        'best',
        'regards',
        'sincerely',
        'cheers',
        'warm regards',
        'kind regards',
        'secureitlab',
        'consultant',
        'contact information',
        'your contact',
    ]
    
    # Check if last lines are sign-offs and remove them
    while lines:
        last_line = lines[-1].strip().lower()
        
        # Check if it's a sign-off line
        is_signoff = False
        for indicator in sign_off_indicators:
            if indicator in last_line:
                is_signoff = True
                break
        
        # Also check for website links pattern (secureitlab.com | secureitlabservices.com)
        if '.com' in last_line and '|' in last_line:
            is_signoff = True
        
        # Check for bracketed placeholders like [Your Contact Information]
        if re.match(r'^\[.*\]$', last_line):
            is_signoff = True
        
        # Check if it's just the sender name
        if last_line == sender["name"].lower():
            is_signoff = True
        
        # If it's a sign-off, remove it and continue
        if is_signoff:
            lines.pop()
        else:
            # Stop removing - we've hit real content
            break
    
    body = '\n'.join(lines).strip()

    # Step 3: Clean up excess spacing
    body = re.sub(r'\n\s*\n+', '\n\n', body)  # Multiple blank lines → single blank line
    body = re.sub(r'  +', ' ', body)  # Multiple spaces → single space

    # Step 4: Convert to HTML paragraphs
    paragraphs = body.split('\n\n')
    html_body = '<html><body style="font-family: Arial, sans-serif; font-size: 14px; line-height: 1.6; color: #333;">\n'

    for para in paragraphs:
        para = para.strip()
        if para:
            html_body += f'<p style="margin-bottom: 15px;">{para}</p>\n'

    # Step 5: Append formatted signature (clean HTML signature replaces all sign-offs)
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
# EMAIL PERSONALIZATION - SMART PLACEHOLDER REPLACEMENT
# ═══════════════════════════════════════════════════════════════════════════════

def personalize_email(subject, body, contact, sender):
    """
    Replace placeholders intelligently:
    
    EXACT MATCHES:
    - [Hiring Manager's Name] / [Hiring Manager Name] → contact name
    - [Company] / [Company Name] → contact company
    - [Your Name] → sender name
    - [Your Position] → "Consultant"
    - [Your Title] / [Your Job Title] → contact job title (from Job Role column)
    
    SMART MATCHES (contains job/title/role/position):
    - [specific job title] → contact job title
    - [job role] → contact job title
    - Any bracket with job/title/role → contact job title
    """
    
    # Define standard exact replacements
    replacements = {
        "[Hiring Manager's Name]": contact["name"],
        "[Hiring Manager Name]": contact["name"],
        "[Your Name]": sender["name"],
        "[Your Position]": "Consultant",
        "[Your Title]": contact["job_role"] if contact["job_role"] else "Cybersecurity Professional",
        "[Your Job Title]": contact["job_role"] if contact["job_role"] else "Cybersecurity Professional",
        "[Company]": contact["company"],
        "[Company Name]": contact["company"],
    }
    
    # Default job title fallback
    default_job_title = contact["job_role"] if contact["job_role"] else "Cybersecurity Professional"
    # Pattern to find bracketed text containing job/title/role/position keywords
    bracket_pattern = r'\[([^\]]*(?:job|title|role|position)[^\]]*)\]'
    
    # ===== REPLACE SUBJECT =====
    for key, value in replacements.items():
        subject = subject.replace(key, value)
    
    # Smart replacement for job title brackets in subject
    subject = re.sub(
        bracket_pattern,
        default_job_title,
        subject,
        flags=re.IGNORECASE
    )
    
    # ===== REPLACE BODY =====
    for key, value in replacements.items():
        body = body.replace(key, value)
    
    # Smart replacement for job title brackets in body
    body = re.sub(
        bracket_pattern,
        default_job_title,
        body,
        flags=re.IGNORECASE
    )
    
    return subject, body

# ═══════════════════════════════════════════════════════════════════════════════
# PARENT JOB ROW - FOR SCRAPED CONTACTS WITH EMPTY JOB ROLE/COMPANY
# ═══════════════════════════════════════════════════════════════════════════════

def find_parent_job_row(all_values, row_number, headers):
    """
    Find the nearest previous row that has Job Role and Company filled.
    This is the "parent job" row for contact rows with empty Job Role/Company.
    
    Returns: (job_role, company) or ("", "") if not found
    """
    try:
        job_role_idx = headers.index("Job Role")
        company_idx = headers.index("Company")
    except ValueError:
        return "", ""
    
    # Work backwards from the given row
    for check_row_idx in range(row_number - 2, 2, -1):  # Start from row before, stop at row 3 (headers)
        if check_row_idx < len(all_values):
            row = all_values[check_row_idx]
            job_role = row[job_role_idx].strip() if job_role_idx < len(row) else ""
            company = row[company_idx].strip() if company_idx < len(row) else ""
            
            # If we found a row with both Job Role and Company filled, return it
            if job_role and company:
                log.info(f"[INFO] Found parent job in row {check_row_idx + 1}: {job_role} @ {company}")
                return job_role, company
    
    log.warning(f"[WARNING] No parent job row found before row {row_number}")
    return "", ""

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

def was_row_sent(db, row_number):
    """
    Check if a row was already sent using MongoDB.
    Returns: True if sent, False if not sent
    """
    if db is None:
        return False
    
    try:
        result = db.google_sheet_emails.find_one({
            "sheet_row": row_number,
            "status": "sent"
        })
        return result is not None
    except Exception as e:
        log.warning(f"[WARNING] Could not check MongoDB for row {row_number}: {str(e)[:60]}")
        return False


def read_contacts_from_sheet(gc, db, start_row=4):
    """
    Read contacts from Google Sheet starting from a specific row.
    Uses MongoDB to skip already-sent rows.
    For rows with empty Job Role/Company, fetches from parent job row.
    start_row: sheet row number (4 = first data row after header in row 3)
    """
    try:
        log.info(f"[INFO] Opening Google Sheet: {GOOGLE_SHEET_NAME}")
        log.info(f"[INFO] Opening tab: {SHEET_TAB}")
        log.info(f"[INFO] Starting from row: {start_row}")

        spreadsheet = gc.open(GOOGLE_SHEET_NAME)
        worksheet = spreadsheet.worksheet(SHEET_TAB)
        all_values = worksheet.get_all_values()

        if not all_values or len(all_values) < 3:
            log.error("[ERROR] Sheet doesn't have enough rows (need at least 3 rows)")
            return []

        log.info(f"[INFO] Sheet has {len(all_values)} rows total")
        headers = all_values[2]  # Row 3 (index 2)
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
        except ValueError as e:
            log.error(f"[ERROR] Required column not found: {e}")
            log.error(f"[ERROR] Available columns: {headers}")
            return []

        # Calculate starting index (start_row is 1-based, all_values is 0-based)
        start_index = max(start_row - 1, 3)  # minimum is row 4 (index 3)
        
        skipped_count = 0
        for row_idx, row in enumerate(all_values[start_index:], start=start_row):
            try:
                if len(row) < max(email_idx, outreach_idx) + 1:
                    continue
                email = row[email_idx].strip() if email_idx < len(row) else ""
                if not email or "@" not in email:
                    continue
                
                # CHECK MONGODB: Skip if already sent
                if was_row_sent(db, row_idx):
                    skipped_count += 1
                    continue
                
                # Get Job Role and Company from current row
                job_role = row[job_role_idx].strip() if job_role_idx < len(row) else ""
                company = row[company_idx].strip() if company_idx < len(row) else ""
                
                # If current row doesn't have Job Role/Company, find parent job row
                if not job_role or not company:
                    parent_job_role, parent_company = find_parent_job_row(all_values, row_idx, headers)
                    if parent_job_role and parent_company:
                        job_role = parent_job_role
                        company = parent_company
                
                contact = {
                    "row_number":    row_idx,
                    "job_role":      job_role,
                    "company":       company,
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

        log.info(f"[OK] Loaded {len(contacts)} new contacts to send (skipped {skipped_count} already sent)")
        return contacts

    except Exception as e:
        log.error(f"[ERROR] Failed to read sheet: {e}")
        import traceback
        log.error(f"[ERROR] Traceback: {traceback.format_exc()}")
        return []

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
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def send_batch_emails(contacts, gc, worksheet, db, sender_index=0):
    """
    Send emails for a batch of contacts.
    Returns: (sent_count, failed_count, updated_sender_index)
    """
    sent_count = 0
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
                log.info(f"        Job:     {contact['job_role']}")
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
                else:
                    log.error(f"        Status:  [FAILED] {error[:60]}")
                    failed_count += 1

                if db is not None:
                    log_to_mongodb(db, contact, sender, subject, body, success, error, cc_email=sender["cc_email"])

            except Exception as e:
                log.error(f"[ERROR] Processing contact: {str(e)[:60]}")
                failed_count += 1

        # Wait between batches if there are more
        if batch_start + BATCH_SIZE < len(contacts):
            remaining = len(contacts) - (batch_start + BATCH_SIZE)
            log.info(f"\n[WAIT] {BATCH_INTERVAL_SECONDS}s until next email... ({remaining} remaining)")
            time.sleep(BATCH_INTERVAL_SECONDS)
    
    return sent_count, failed_count, sender_index


def main():
    log.info("\n" + "="*70)
    log.info("[START] GOOGLE SHEET EMAIL SENDER - CONTINUOUS MODE (24/7)")
    log.info("[MODE] Will check for new rows every hour")
    log.info("[NOTE] Uses parent job row for contacts with empty Job Role/Company")
    log.info("="*70 + "\n")

    gc = authenticate_google_sheets()
    if gc is None:
        log.error("[ERROR] Cannot proceed without Google Sheets")
        return

    db = get_mongodb()
    if db is not None:
        log.info("[OK] MongoDB connected")
    else:
        log.warning("[WARNING] MongoDB unavailable - will use sheet only")

    try:
        spreadsheet = gc.open(GOOGLE_SHEET_NAME)
        worksheet   = spreadsheet.worksheet(SHEET_TAB)
    except Exception as e:
        log.error(f"[ERROR] Could not open worksheet: {str(e)[:60]}")
        return

    log.info("\n" + "="*70)
    log.info("[CONFIG] CONTINUOUS EMAIL SENDING")
    log.info("="*70)
    log.info(f"Starting row:         {START_ROW}")
    log.info(f"Check interval:       Every 1 hour")
    log.info(f"Batch size:           {BATCH_SIZE} email(s)")
    log.info(f"Wait between emails:  {BATCH_INTERVAL_SECONDS}s ({BATCH_INTERVAL_SECONDS/60:.1f}min)")
    log.info(f"\nCC EMAILS BY SENDER:")
    for s in SENDER_ACCOUNTS:
        log.info(f"  {s['name']:12} → {s['cc_email']}")
    log.info(f"\nMode: CONTINUOUS (will run forever)")
    log.info(f"Tracking: MongoDB database")
    log.info(f"Parent Job: Automatically finds parent job row for empty Job Role/Company")
    log.info("="*70 + "\n")

    sender_index = 0
    session_sent_count = 0
    session_failed_count = 0
    check_count = 0

    # ===== CONTINUOUS LOOP =====
    while True:
        check_count += 1
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        log.info("\n" + "="*70)
        log.info(f"[CHECK #{check_count}] {current_time}")
        log.info("="*70)
        
        try:
            # Read all contacts from START_ROW onwards
            # Automatically skips rows marked as sent in MongoDB
            # Automatically fetches parent job for empty Job Role/Company
            contacts = read_contacts_from_sheet(gc, db, start_row=START_ROW)
            
            if not contacts:
                log.info("[INFO] No unsent contacts found")
                log.info(f"[INFO] Waiting... Next check in 1 hour")
                log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
                log.info(f"[TIME] Next check: {next_check}\n")
                time.sleep(3600)  # Wait 1 hour
                continue
            
            log.info(f"\n[FOUND] {len(contacts)} unsent contact(s) to process")
            log.info(f"[PROCESSING] Sending emails...\n")
            
            # Send emails for all unsent contacts
            sent, failed, sender_index = send_batch_emails(contacts, gc, worksheet, db, sender_index)
            
            session_sent_count += sent
            session_failed_count += failed
            
            # Log session stats
            log.info("\n" + "="*70)
            log.info(f"[BATCH COMPLETE] Check #{check_count} Summary")
            log.info("="*70)
            log.info(f"[THIS BATCH] Sent:   {sent}")
            log.info(f"[THIS BATCH] Failed: {failed}")
            log.info(f"[SESSION]   Sent:   {session_sent_count}")
            log.info(f"[SESSION]   Failed: {session_failed_count}")
            if sent + failed > 0:
                rate = (sent / (sent + failed)) * 100
                log.info(f"[BATCH RATE] {rate:.1f}% success")
            log.info("="*70)
            
            # All emails sent for this check, wait for next hour
            log.info(f"\n[WAITING] All emails sent. Next check in 1 hour...")
            log.info(f"[TIME] Current: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            next_check = (datetime.now() + __import__('datetime').timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
            log.info(f"[TIME] Next check: {next_check}\n")
            
            time.sleep(3600)  # Wait 1 hour before checking again
            
        except Exception as e:
            log.error(f"[ERROR] Unexpected error in main loop: {str(e)[:100]}")
            log.error(f"[RETRY] Will retry in 1 hour...")
            time.sleep(3600)

if __name__ == "__main__":
    main()