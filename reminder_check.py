import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# --- CONFIGURATION SETTINGS ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "infra@printo.in"
EMAIL_PASS = "your-printo-app-password"
GROUP_EMAIL = "infra@printo.in"
# ------------------------------

LOG_PRINTO = os.path.join(os.path.expanduser('~'), 'infra_dashboard', 'log_printo.txt')
LOG_CANVERA = os.path.join(os.path.expanduser('~'), 'infra_dashboard', 'log_canvera.txt')
today_str = datetime.now().strftime("%Y-%m-%d")

def check_is_submitted(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            if f.read().strip() == today_str:
                return True
    return False

printo_done = check_is_submitted(LOG_PRINTO)
canvera_done = check_is_submitted(LOG_CANVERA)

# Trigger email compilation if either asset sheet is missing 
if not printo_done or not canvera_done:
    missing_companies = []
    if not printo_done: missing_companies.append("PRINTO")
    if not canvera_done: missing_companies.append("CANVERA")
    
    msg = MIMEMultipart()
    msg['From'] = EMAIL_USER
    msg['To'] = GROUP_EMAIL
    msg['Subject'] = f"⚠️ CRITICAL INFRA ALERT: Missing Checklists for {', '.join(missing_companies)}"
    
    body = f"""Urgent Warning Notice,

The operational maintenance tracking dashboard shows that the 10:00 AM submission window closed without receiving verified records for:

Missing Operations Entity: {', '.join(missing_companies)}
Target Evaluation Date: {today_str}

Action Required:
Engineers on shift (Anand / Bharatha / Balaji) must access the management portal interface immediately to select the corresponding missing company module, complete the checklist items, and attach log sheets.
"""
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, GROUP_EMAIL, msg.as_string())
        server.quit()
        print(f"Alert notifications issued regarding: {missing_companies}")
    except Exception as e:
        print(f"SMTP Critical Failure: {e}")
else:
    print("All enterprise elements successfully recorded before deadline.")
