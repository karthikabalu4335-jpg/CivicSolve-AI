import json
import os
import uuid
import time

from flask import Blueprint, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from model.solution_generator import generate_solution
from model.category_classifier import classify_problem
from model.similar_problem_detector import find_similar_problems
from database.db import get_db_connection

problem_bp = Blueprint("problems", __name__)

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "uploads"
)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

DEPARTMENT_MAPPING = {
    "Water": "Water Department",
    "Waste": "Sanitation Department",
    "Road": "Roads Department",
    "Electricity": "Electricity Department"
}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def get_authenticated_user(connection):
    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return None

    token = token[7:].strip()

    if not token:
        return None

    return connection.execute(
        """
        SELECT id, name, email, role
        FROM users
        WHERE api_token = ?
        """,
        (token,)
    ).fetchone()


def get_authenticated_officer(connection):
    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return None

    token = token[7:].strip()

    if not token:
        return None

    return connection.execute(
        """
        SELECT id, name, email, department
        FROM users
        WHERE api_token = ? AND role = 'officer'
        """,
        (token,)
    ).fetchone()


def format_problem(row):
    try:
        solutions = json.loads(row["solutions"] or "[]")
    except (ValueError, TypeError):
        solutions = []

    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "category": row["category"],
        "department": row["department"],
        "district": row["district"],
        "village": row["village"],
        "location": row["location"],
        "image_url": (
            f"/api/problems/uploads/{row['image_path']}"
            if row["image_path"] else None
        ),
        "solutions": solutions
    }


# Submit community problem
@problem_bp.route("/submit", methods=["POST"])
def submit_problem():

    start_time = time.time()

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    district = request.form.get("district", "").strip()
    village = request.form.get("village", "").strip()
    location = request.form.get("location", "").strip()

    if not title or not description:
        return jsonify({
            "error": "Title and description are required"
        }), 400

    try:
        print("STEP 1: Checking similar problems...")
        step_start = time.time()

        similar_problems = find_similar_problems(
            title, description
        )

        print(
            "Similar problem checking completed:",
            round(time.time() - step_start, 2),
            "seconds"
        )

        print("STEP 2: Classifying category...")
        step_start = time.time()

        category = classify_problem(title, description)

        print(
            "Category classification completed:",
            round(time.time() - step_start, 2),
            "seconds"
        )

        department = DEPARTMENT_MAPPING.get(
            category,
            "General Department"
        )

        image = request.files.get("image")
        image_filename = None

        if image and image.filename:
            if not allowed_file(image.filename):
                return jsonify({
                    "error": "Only PNG, JPG, JPEG and WEBP images are allowed"
                }), 400

            original_name = secure_filename(image.filename)
            extension = original_name.rsplit(".", 1)[1].lower()

            image_filename = f"{uuid.uuid4().hex}.{extension}"

            image.save(
                os.path.join(UPLOAD_FOLDER, image_filename)
            )

        print("STEP 3: Generating AI solutions...")
        step_start = time.time()

        solutions = generate_solution(title, description)

        print(
            "AI solution generation completed:",
            round(time.time() - step_start, 2),
            "seconds"
        )

        if not solutions:
            solutions = [
                "Identify the main cause of the problem.",
                "Collect feedback from affected residents.",
                "Inform the concerned department.",
                "Plan a practical solution.",
                "Monitor the improvement regularly."
            ]

        print("STEP 4: Saving problem to database...")
        step_start = time.time()

        connection = get_db_connection()

        try:
            cursor = connection.execute(
                """
                INSERT INTO problems
                (
                    title, description, status, solutions, category,
                    district, village, location, image_path, department
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    description,
                    "Submitted",
                    json.dumps(solutions),
                    category,
                    district,
                    village,
                    location,
                    image_filename,
                    department
                )
            )

            problem_id = cursor.lastrowid
            connection.commit()

        finally:
            connection.close()

        print(
            "Database save completed:",
            round(time.time() - step_start, 2),
            "seconds"
        )

        print(
            "TOTAL SUBMISSION TIME:",
            round(time.time() - start_time, 2),
            "seconds"
        )

        return jsonify({
            "message": "Problem submitted successfully!",
            "problem": {
                "id": problem_id,
                "title": title,
                "description": description,
                "status": "Submitted",
                "category": category,
                "department": department,
                "district": district,
                "village": village,
                "location": location,
                "image_url": (
                    f"/api/problems/uploads/{image_filename}"
                    if image_filename else None
                ),
                "solutions": solutions
            },
            "similar_problems": similar_problems
        }), 201

    except Exception as error:
        print("PROBLEM SUBMISSION ERROR:", str(error))

        return jsonify({
            "error": "Unable to submit problem. Please try again."
        }), 500


# Get all community problems
@problem_bp.route("/all", methods=["GET"])
def get_all_problems():

    connection = get_db_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM problems ORDER BY id DESC"
        ).fetchall()

        problems = [format_problem(row) for row in rows]

        return jsonify({
            "total_problems": len(problems),
            "problems": problems
        }), 200

    finally:
        connection.close()


# Get department-specific officer problems
@problem_bp.route("/officer", methods=["GET"])
def get_officer_problems():

    connection = get_db_connection()

    try:
        officer = get_authenticated_officer(connection)

        if not officer:
            return jsonify({
                "error": "Officer authentication required."
            }), 401

        if not officer["department"]:
            return jsonify({
                "error": "No department assigned to this officer."
            }), 403

        rows = connection.execute(
            """
            SELECT * FROM problems
            WHERE department = ?
            ORDER BY id DESC
            """,
            (officer["department"],)
        ).fetchall()

        problems = [format_problem(row) for row in rows]

        return jsonify({
            "department": officer["department"],
            "total_problems": len(problems),
            "problems": problems
        }), 200

    finally:
        connection.close()


# Update problem status
@problem_bp.route("/<int:problem_id>/status", methods=["PUT"])
def update_problem_status(problem_id):

    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "").strip()

    allowed_statuses = [
        "Submitted",
        "Pending",
        "In Progress",
        "Resolved"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "error": "Invalid status"
        }), 400

    connection = get_db_connection()

    try:
        officer = get_authenticated_officer(connection)

        if not officer:
            return jsonify({
                "error": "Officer authentication required."
            }), 401

        problem = connection.execute(
            """
            SELECT id, department
            FROM problems
            WHERE id = ?
            """,
            (problem_id,)
        ).fetchone()

        if not problem:
            return jsonify({
                "error": "Problem not found"
            }), 404

        if problem["department"] != officer["department"]:
            return jsonify({
                "error": "Access denied. This problem belongs to another department."
            }), 403

        connection.execute(
            """
            UPDATE problems
            SET status = ?
            WHERE id = ?
            """,
            (new_status, problem_id)
        )

        connection.commit()

        return jsonify({
            "message": "Problem status updated successfully!",
            "problem_id": problem_id,
            "status": new_status
        }), 200

    finally:
        connection.close()


# Get collaboration details for a problem
@problem_bp.route("/<int:problem_id>/collaboration", methods=["GET"])
def get_collaboration(problem_id):

    connection = get_db_connection()

    try:
        problem = connection.execute(
            "SELECT id FROM problems WHERE id = ?",
            (problem_id,)
        ).fetchone()

        if not problem:
            return jsonify({"error": "Problem not found"}), 404

        user = get_authenticated_user(connection)

        support_count = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM problem_support
            WHERE problem_id = ?
            """,
            (problem_id,)
        ).fetchone()["total"]

        supported = False

        if user:
            supported = connection.execute(
                """
                SELECT id FROM problem_support
                WHERE problem_id = ? AND user_id = ?
                """,
                (problem_id, user["id"])
            ).fetchone() is not None

        comments = connection.execute(
            """
            SELECT problem_comments.id,
                   problem_comments.comment,
                   problem_comments.created_at,
                   users.name AS user_name
            FROM problem_comments
            JOIN users ON users.id = problem_comments.user_id
            WHERE problem_comments.problem_id = ?
            ORDER BY problem_comments.id DESC
            """,
            (problem_id,)
        ).fetchall()

        solutions = connection.execute(
            """
            SELECT community_solutions.id,
                   community_solutions.solution,
                   community_solutions.created_at,
                   users.name AS user_name
            FROM community_solutions
            JOIN users ON users.id = community_solutions.user_id
            WHERE community_solutions.problem_id = ?
            ORDER BY community_solutions.id DESC
            """,
            (problem_id,)
        ).fetchall()

        return jsonify({
            "support_count": support_count,
            "supported": supported,
            "comments": [dict(row) for row in comments],
            "community_solutions": [dict(row) for row in solutions]
        }), 200

    finally:
        connection.close()


# Support or remove support from a problem
@problem_bp.route("/<int:problem_id>/support", methods=["POST"])
def toggle_problem_support(problem_id):

    connection = get_db_connection()

    try:
        user = get_authenticated_user(connection)

        if not user:
            return jsonify({
                "error": "Please login to support a problem."
            }), 401

        problem = connection.execute(
            "SELECT id FROM problems WHERE id = ?",
            (problem_id,)
        ).fetchone()

        if not problem:
            return jsonify({"error": "Problem not found"}), 404

        existing = connection.execute(
            """
            SELECT id FROM problem_support
            WHERE problem_id = ? AND user_id = ?
            """,
            (problem_id, user["id"])
        ).fetchone()

        if existing:
            connection.execute(
                """
                DELETE FROM problem_support
                WHERE problem_id = ? AND user_id = ?
                """,
                (problem_id, user["id"])
            )
            supported = False
        else:
            connection.execute(
                """
                INSERT INTO problem_support (problem_id, user_id)
                VALUES (?, ?)
                """,
                (problem_id, user["id"])
            )
            supported = True

        connection.commit()

        support_count = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM problem_support
            WHERE problem_id = ?
            """,
            (problem_id,)
        ).fetchone()["total"]

        return jsonify({
            "message": "Support updated successfully!",
            "supported": supported,
            "support_count": support_count
        }), 200

    finally:
        connection.close()


# Add a community comment
@problem_bp.route("/<int:problem_id>/comments", methods=["POST"])
def add_problem_comment(problem_id):

    data = request.get_json(silent=True) or {}
    comment = data.get("comment", "").strip()

    if not comment:
        return jsonify({"error": "Comment cannot be empty."}), 400

    if len(comment) > 1000:
        return jsonify({"error": "Comment must be under 1000 characters."}), 400

    connection = get_db_connection()

    try:
        user = get_authenticated_user(connection)

        if not user:
            return jsonify({
                "error": "Please login to comment."
            }), 401

        problem = connection.execute(
            "SELECT id FROM problems WHERE id = ?",
            (problem_id,)
        ).fetchone()

        if not problem:
            return jsonify({"error": "Problem not found"}), 404

        cursor = connection.execute(
            """
            INSERT INTO problem_comments
            (problem_id, user_id, comment)
            VALUES (?, ?, ?)
            """,
            (problem_id, user["id"], comment)
        )

        connection.commit()

        return jsonify({
            "message": "Comment added successfully!",
            "comment": {
                "id": cursor.lastrowid,
                "user_name": user["name"],
                "comment": comment
            }
        }), 201

    finally:
        connection.close()


# Share a community solution
@problem_bp.route("/<int:problem_id>/community-solutions", methods=["POST"])
def add_community_solution(problem_id):

    data = request.get_json(silent=True) or {}
    solution = data.get("solution", "").strip()

    if not solution:
        return jsonify({"error": "Solution cannot be empty."}), 400

    if len(solution) > 1500:
        return jsonify({"error": "Solution must be under 1500 characters."}), 400

    connection = get_db_connection()

    try:
        user = get_authenticated_user(connection)

        if not user:
            return jsonify({
                "error": "Please login to share a solution."
            }), 401

        problem = connection.execute(
            "SELECT id FROM problems WHERE id = ?",
            (problem_id,)
        ).fetchone()

        if not problem:
            return jsonify({"error": "Problem not found"}), 404

        cursor = connection.execute(
            """
            INSERT INTO community_solutions
            (problem_id, user_id, solution)
            VALUES (?, ?, ?)
            """,
            (problem_id, user["id"], solution)
        )

        connection.commit()

        return jsonify({
            "message": "Your solution has been shared!",
            "solution": {
                "id": cursor.lastrowid,
                "user_name": user["name"],
                "solution": solution
            }
        }), 201

    finally:
        connection.close()


# Uploaded problem images
@problem_bp.route("/uploads/<filename>", methods=["GET"])
def get_uploaded_image(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )