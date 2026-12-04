import os
import re

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import fitz
from docx import Document

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx"}

SKILLS = [
    "python", "java", "html", "css", "javascript",
    "flask", "django", "sql", "mongodb",
    "machine learning", "deep learning",
    "numpy", "pandas", "matplotlib",
    "seaborn", "scikit-learn",
    "tensorflow", "pytorch",
    "data analysis", "power bi", "tableau",
    "git", "github", "rest api"
]

JOBS = [
    {
        "title": "Python Developer",
        "skills": ["python", "flask", "django", "sql", "git"]
    },
    {
        "title": "Machine Learning Engineer",
        "skills": ["python", "machine learning", "numpy",
                   "pandas", "scikit-learn"]
    },
    {
        "title": "Data Analyst",
        "skills": ["python", "sql", "pandas", "numpy",
                   "power bi", "tableau"]
    },
    {
        "title": "AI Engineer",
        "skills": ["python", "machine learning",
                   "deep learning", "tensorflow"]
    },
    {
        "title": "Frontend Developer",
        "skills": ["html", "css", "javascript", "git"]
    }
]


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def extract_text(filepath, extension):

    if extension == "pdf":

        pdf = fitz.open(filepath)

        text = ""

        for page in pdf:
            text += page.get_text()

        pdf.close()

        return text

    elif extension == "docx":

        document = Document(filepath)

        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    return ""


def extract_skills(text):

    text = re.sub(r"\s+", " ", text.lower())

    found_skills = []

    for skill in SKILLS:

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill)
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text):

            found_skills.append(skill)

    return found_skills


def recommend_jobs(resume_skills):

    recommendations = []

    for job in JOBS:

        required = set(job["skills"])
        matched = required.intersection(resume_skills)

        percentage = round(
            len(matched) / len(required) * 100
        )

        recommendations.append({
            "title": job["title"],
            "match": percentage,
            "matched_skills": sorted(matched),
            "missing_skills": sorted(required - resume_skills)
        })

    recommendations.sort(
        key=lambda item: item["match"],
        reverse=True
    )

    return recommendations


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    if "resume" not in request.files:

        return jsonify({"error": "Please upload a resume."}), 400

    file = request.files["resume"]

    if file.filename == "":

        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(file.filename):

        return jsonify({
            "error": "Upload only PDF or DOCX files."
        }), 400

    filename = secure_filename(file.filename)

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(filepath)

    try:

        extension = filename.rsplit(".", 1)[1].lower()

        resume_text = extract_text(filepath, extension)

        if not resume_text.strip():

            return jsonify({
                "error": "No readable text found in this resume."
            }), 400

        resume_skills = set(extract_skills(resume_text))

        recommendations = recommend_jobs(resume_skills)

        return jsonify({

            "skills": sorted(resume_skills),

            "recommendations": recommendations

        })

    except Exception:

        app.logger.exception("Resume processing failed")

        return jsonify({
            "error": "Unable to process this resume."
        }), 500

    finally:

        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":

    app.run(debug=True)