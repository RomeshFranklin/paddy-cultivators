from flask import Flask, render_template, request, jsonify, send_from_directory, abort
from datetime import datetime
import os
import csv


from flask import Flask, render_template, send_from_directory
import os

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/docs/<path:filename>")
def docs(filename):
    return send_from_directory(os.path.join("static","assets","project_docs"), filename)

if __name__ == "__main__":
    app.run()



app = Flask(__name__, static_folder="static", template_folder="templates")

# Dev convenience
app.config["TEMPLATES_AUTO_RELOAD"] = True

# ---------- Paths ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

CONTACT_LOG = os.path.join(LOG_DIR, "contact_messages.csv")

# Where downloadable docs live: static/assets/project_docs/...
PROJECT_DOCS_DIR = os.path.join(app.static_folder, "assets", "project_docs")
os.makedirs(PROJECT_DOCS_DIR, exist_ok=True)  # safe even if exists


# ---------- Helpers ----------
def append_contact_row(data: dict) -> None:
    """Save contact form submissions to a CSV for later reference."""
    file_exists = os.path.isfile(CONTACT_LOG)
    with open(CONTACT_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["time", "from_name", "from_email", "subject", "message", "ip"],
        )
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)


# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(ok=True)


@app.route("/contact", methods=["POST"])
def contact():
    """
    Accepts EITHER JSON (fetch/axios) OR form-encoded (HTML form POST).
    """
    try:
        if request.is_json:
            data = request.get_json(silent=True) or {}
        else:
            # Handle standard form submissions
            data = {
                "from_name": request.form.get("from_name", ""),
                "from_email": request.form.get("from_email", ""),
                "subject": request.form.get("subject", ""),
                "message": request.form.get("message", ""),
            }

        from_name = (data.get("from_name") or "").strip()
        from_email = (data.get("from_email") or "").strip()
        subject = (data.get("subject") or "").strip()
        message = (data.get("message") or "").strip()

        # Basic validation
        if not (from_name and from_email and subject and message):
            return jsonify(ok=False, error="All fields are required."), 400

        append_contact_row(
            {
                "time": datetime.utcnow().isoformat(timespec="seconds") + "Z",
                "from_name": from_name,
                "from_email": from_email,
                "subject": subject,
                "message": message,
                "ip": request.headers.get("X-Forwarded-For", request.remote_addr),
            }
        )

        return jsonify(ok=True), 200

    except Exception:
        # Keep error generic for safety
        return jsonify(ok=False, error="Server error. Please try again."), 500


@app.route("/download/<path:filename>")
def download(filename: str):
    """
    Serve files from static/assets/project_docs with a friendly download.
    Example: /download/IT19246406_Final_Report.pdf
    """
    full_path = os.path.join(PROJECT_DOCS_DIR, filename)
    if not os.path.isfile(full_path):
        abort(404)

    # as_attachment=True prompts browser "Save as..."
    resp = send_from_directory(PROJECT_DOCS_DIR, filename, as_attachment=True)
    # Small cache hint (optional)
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


# ---------- Main ----------
if __name__ == "__main__":
    # For local dev only. In production use gunicorn/uwsgi + reverse proxy.
    app.run(debug=True, host="127.0.0.1", port=5000)
