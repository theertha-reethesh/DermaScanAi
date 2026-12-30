
from flask import Flask, render_template, request
from pathlib import Path
from werkzeug.utils import secure_filename
import sqlite3
import uuid

from modules.ocr import extract_text
from modules.ingredient_matcher import match_ingredients

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "ingredients.db"
UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    connection = get_db_connection()

    ingredient_count = connection.execute(
        "SELECT COUNT(*) FROM ingredients"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "index.html",
        ingredient_count=ingredient_count
    )


@app.route("/scan", methods=["POST"])
def scan():

    if "image" not in request.files:
        return "No image uploaded.", 400

    file = request.files["image"]

    if file.filename == "":
        return "Please select an image.", 400

    if not allowed_file(file.filename):
        return "Unsupported image format.", 400

    extension = file.filename.rsplit(".", 1)[1].lower()
    filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
    image_path = UPLOAD_FOLDER / filename

    file.save(image_path)

    try:
        extracted_text = extract_text(image_path)

        results = match_ingredients(extracted_text)

        exact = sum(
            item["status"] == "Exact match"
            for item in results
        )

        possible = sum(
            item["status"] == "Possible match - verify"
            for item in results
        )

        unmatched = sum(
            item["status"] == "Unmatched"
            for item in results
        )

        return render_template(
            "results.html",
            results=results,
            extracted_text=extracted_text,
            total=len(results),
            exact=exact,
            possible=possible,
            unmatched=unmatched
        )

    except Exception as error:
        return f"Analysis failed: {error}", 500


@app.errorhandler(413)
def file_too_large(error):
    return "Image must be smaller than 10 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
