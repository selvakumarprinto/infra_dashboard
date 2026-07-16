import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# --- YOUR EXISTING CONFIG ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "infra@printo.in"
EMAIL_PASS = "your-printo-app-password"  # Replace with your app password
GROUP_EMAIL = "infra@printo.in"

print("🔄 Attempting connection to SMTP server...")

try:
    # 1. Test Connection & Handshake
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10)
    server.set_debuglevel(1)  # Enables full log details in the terminal
    server.starttls()
    print("✅ Secure connection established.")
    
    # 2. Test Login authentication
    server.login(EMAIL_USER, EMAIL_PASS)
    print("✅ Authentication successful!")
    
    # 3. Test sending a dummy email
    msg = MIMEMultipart()
    msg['From'] = EMAIL_USER
    msg['To'] = GROUP_EMAIL
    msg['Subject'] = "⚙️ SMTP Pipeline Test"
    msg.attach(MIMEText("This is a automated verification test message.", 'plain'))
    
    server.sendmail(EMAIL_USER, GROUP_EMAIL, msg.as_string())
    print("✅ Test mail sent successfully!")
    
    server.quit()
    print("\n🎉 Everything is working perfectly!")

except smtplib.SMTPAuthenticationError:
    print("\n❌ Error: Authentication failed! Check your App Password.")
    print("💡 Note: Standard passwords don't work with Gmail SMTP. You must use a 16-character App Password.")
except smtplib.SMTPConnectError:
    print("\n❌ Error: Could not connect to the mail server. Port 587 might be blocked by your network/firewall.")
except Exception as e:
    print(f"\n❌ Error: {e}")
