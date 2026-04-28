import os
import uuid
import logging
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from model import load_or_train_model, predict_role
from utils import extract_text, extract_skills, skill_gap_analysis
from ai_helper import get_resume_tips, get_career_roadmap

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod")
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {"pdf", "docx"}
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

log.info("Loading ML model ...")
pipeline = load_or_train_model()
log.info("Model ready.")


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/upload")
def upload():
    return render_template("upload.html")


@app.route("/results")
def results():
    return render_template("results.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No file part in request"}), 400

    file = request.files["resume"]

    if not file or file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF and DOCX files are accepted"}), 400

    ext = file.filename.rsplit(".", 1)[1].lower()
    save_name = secure_filename(f"{uuid.uuid4().hex}.{ext}")
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], save_name)
    file.save(save_path)
    log.info(f"Saved upload -> {save_path}")

    try:
        text = extract_text(save_path)
        if not text.strip():
            return jsonify({"error": "Could not extract text. Use a text-based PDF, not a scanned image."}), 422

        skills = extract_skills(text)
        role, confidence = predict_role(pipeline, skills)
        gap_data = skill_gap_analysis(skills, role)
        tips     = get_resume_tips(skills, role)
        roadmap  = get_career_roadmap(role)

        return jsonify({
            "role":           role,
            "confidence":     confidence,
            "skills":         skills,
            "missing_skills": gap_data["missing"],
            "matched_skills": gap_data["matched"],
            "required_skills":gap_data["required"],
            "tips":           tips,
            "roadmap":        roadmap,
        })

    except Exception as e:
        log.error(f"Analysis error: {e}", exc_info=True)
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500
    finally:
        try:
            os.remove(save_path)
        except Exception:
            pass


@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "File too large. Maximum allowed size is 5 MB."}), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
