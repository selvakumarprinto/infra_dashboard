import os
import json
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from flask import Flask, render_template, request, redirect, flash, url_for, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "premium_infra_secure_key"

# Paths
BASE_DIR = os.path.join(os.path.expanduser('~'), 'infra_dashboard')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

DATA_FILE = os.path.join(BASE_DIR, 'submissions.json')
LOG_PRINTO = os.path.join(BASE_DIR, 'log_printo.txt')
LOG_CANVERA = os.path.join(BASE_DIR, 'log_canvera.txt')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- CONFIGURATION SETTINGS ---
ADMIN_PASSWORD = "PrintoAdmin@2026"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "selvakumar.m@printo.in"
EMAIL_PASS = "drajdnuoxjmkarjj"
GROUP_EMAIL = "infra@printo.in"
# ------------------------------

def load_records():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_all_records(records):
    with open(DATA_FILE, 'w') as f:
        json.dump(records, f, indent=4)

def calculate_dashboard_metrics(records):
    # Updated engineer list including Shanteshwar Maddheshia and Siva
    engineers = ["Anand", "Balaji", "Bharatha", "Abu", "Selva", "Solomon", "Prakasha", "Shanteshwar Maddheshia", "Siva"]
    stats = {eng: {"total_count": 0, "printo_sla": 0.0, "canvera_sla": 0.0, "rating": "Poor", "today_status": "Pending"} for eng in engineers}

    today_str = datetime.now().strftime("%Y-%m-%d")

    for eng in engineers:
        eng_records = [r for r in records if r.get("engineer") == eng]
        stats[eng]["total_count"] = len(eng_records)

        # --- Check Today's Status ---
        today_recs = [r for r in eng_records if r.get("date") == today_str]
        if today_recs:
            # Check the latest submission for today
            latest_today = today_recs[-1]
            if latest_today.get("sla_rating") == "ON TIME":
                stats[eng]["today_status"] = "Completed (On Time)"
            else:
                stats[eng]["today_status"] = "Completed (Delayed)"
        else:
            stats[eng]["today_status"] = "Pending"
        # -----------------------------

        printo_rec = [r for r in eng_records if r.get("company") == "Printo"]
        canvera_rec = [r for r in eng_records if r.get("company") == "Canvera"]

        if printo_rec:
            printo_scores = [100 if r.get("sla_rating") == "ON TIME" else 0 for r in printo_rec]
            stats[eng]["printo_sla"] = round(sum(printo_scores) / len(printo_rec), 1)

        if canvera_rec:
            canvera_scores = [100 if r.get("sla_rating") == "ON TIME" else 0 for r in canvera_rec]
            stats[eng]["canvera_sla"] = round(sum(canvera_scores) / len(canvera_rec), 1)

        all_scores = [100 if r.get("sla_rating") == "ON TIME" else 0 for r in eng_records]
        if all_scores:
            avg_score = sum(all_scores) / len(all_scores)
            if avg_score >= 90:
                stats[eng]["rating"] = "Very Good"
            elif avg_score >= 60:
                stats[eng]["rating"] = "Good"
            else:
                stats[eng]["rating"] = "Poor"
        else:
            stats[eng]["rating"] = "No Data"

    return stats

def send_email(subject, body, attachment_path=None):
    msg = MIMEMultipart()
    msg['From'] = EMAIL_USER
    msg['To'] = GROUP_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    if attachment_path and os.path.exists(attachment_path):
        try:
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
            msg.attach(part)
        except Exception as e:
            print(f"Failed attachment: {e}")

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, GROUP_EMAIL, msg.as_string())
        server.quit()
    except Exception as e:
        print(f"SMTP Error: {e}")

@app.route('/', methods=['GET', 'POST'])
def index():
    records = load_records()
    metrics = calculate_dashboard_metrics(records)

    if request.method == 'POST':
        company = request.form.get('company')
        engineer = request.form.get('engineer')
        machine = "Checked" if request.form.get('machine') else "Not Checked"
        electrical = "Checked" if request.form.get('electrical') else "Not Checked"
        dg = "Checked" if request.form.get('dg') else "Not Checked"
        ac = "Checked" if request.form.get('ac') else "Not Checked"
        facilities = "Checked" if request.form.get('facilities') else "Not Checked"
        it = "Checked" if request.form.get('it') else "Not Checked"

        bd1 = request.form.get('breakdown_details_1', '').strip()
        bd2 = request.form.get('breakdown_details_2', '').strip()
        bd3 = request.form.get('breakdown_details_3', '').strip()
        remarks = request.form.get('remarks', '').strip()

        now = datetime.now()
        current_time_str = now.strftime("%Y-%m-%d %H:%M:%S")

        # --- SLA Target update: changed boundary from 10 to 11 ---
        if now.hour >= 11:
            sla_rating = "DELAYED"
            badge_icon = "🟡"
        else:
            sla_rating = "ON TIME"
            badge_icon = "🟢"

        filename = ""
        file = request.files.get('file_upload')
        if file and file.filename != '':
            filename = f"{int(now.timestamp())}_{secure_filename(file.filename)}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_record = {
            "id": f"rec_{int(now.timestamp())}",
            "date": now.strftime("%Y-%m-%d"),
            "timestamp": current_time_str,
            "company": company,
            "engineer": engineer,
            "machine": machine,
            "electrical": electrical,
            "dg": dg,
            "ac": ac,
            "facilities": facilities,
            "it": it,
            "breakdown_details_1": bd1 if bd1 else "None",
            "breakdown_details_2": bd2 if bd2 else "None",
            "breakdown_details_3": bd3 if bd3 else "None",
            "remarks": remarks if remarks else "None",
            "sla_rating": sla_rating,
            "filename": filename
        }

        records.append(new_record)
        save_all_records(records)

        log_target = LOG_PRINTO if company == "Printo" else LOG_CANVERA
        with open(log_target, "a") as lf:
            lf.write(f"[{current_time_str}] Eng: {engineer} | SLA: {sla_rating} | M:{machine} E:{electrical} DG:{dg} AC:{ac} FAC:{facilities} IT:{it} | BD1: {new_record['breakdown_details_1']} | BD2: {new_record['breakdown_details_2']} | BD3: {new_record['breakdown_details_3']} | Remarks: {new_record['remarks']}\n")

        email_body = (
            f"Infrastructure Matrix update processed for {company}.\n"
            f"Engineer: {engineer}\n"
            f"Submission Status: {badge_icon} {sla_rating}\n\n"
            f"Checklist Items:\n"
            f"- Machine: {machine}\n"
            f"- Electrical Panel: {electrical}\n"
            f"- DG: {dg}\n"
            f"- AC: {ac}\n"
            f"- Facilities: {facilities}\n"
            f"- IT: {it}\n\n"
            f"Breakdown Note 1: {new_record['breakdown_details_1']}\n"
            f"Breakdown Note 2: {new_record['breakdown_details_2']}\n"
            f"Breakdown Note 3: {new_record['breakdown_details_3']}\n"
            f"Notes / Remarks: {new_record['remarks']}"
        )
        full_file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename) if filename else None
        send_email(f"[{sla_rating}] Infrastructure Log: {engineer} - {company}", email_body, full_file_path)

        flash("System verification logs updated successfully!", "success")
        return redirect(url_for('index'))

    return render_template('index.html', metrics=metrics, records=records)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/delete/<record_id>', methods=['POST'])
def delete_record(record_id):
    admin_pass = request.form.get('admin_password')
    if admin_pass != ADMIN_PASSWORD:
        flash("Unauthorized clearance: Incorrect credentials.", "error")
        return redirect(url_for('index'))

    records = load_records()
    target_record = next((r for r in records if r.get('id') == record_id), None)

    if target_record and target_record.get('filename'):
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], target_record['filename']))
        except:
            pass

    filtered_records = [r for r in records if r.get('id') != record_id]
    save_all_records(filtered_records)
    flash("Record and associated binary uploads successfully cleared.", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
