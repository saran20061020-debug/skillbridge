from flask import Blueprint, request, jsonify, g

from db import db_cursor
from auth_utils import login_required

skills_bp = Blueprint("skills", __name__)

ALLOWED_LEVELS = {"Beginner", "Intermediate", "Advanced"}


@skills_bp.route("/catalog", methods=["GET"])
@login_required
def get_catalog():
    with db_cursor() as cursor:
        cursor.execute("SELECT name FROM skills ORDER BY name")
        skills = [row["name"] for row in cursor.fetchall()]

    return jsonify({"skills": skills})


@skills_bp.route("", methods=["GET"])
@login_required
def get_my_skills():
    with db_cursor() as cursor:
        cursor.execute("""
            SELECT s.name FROM student_skills ss
            JOIN skills s ON s.id = ss.skill_id
            WHERE ss.user_id = %s
            ORDER BY s.name
        """, (g.user_id,))
        skills = [row["name"] for row in cursor.fetchall()]

        cursor.execute("SELECT skill_level FROM users WHERE id = %s", (g.user_id,))
        row = cursor.fetchone()
        level = row["skill_level"] if row else "Beginner"

    return jsonify({"skills": skills, "level": level})


@skills_bp.route("", methods=["PUT"])
@login_required
def save_my_skills():
    data = request.get_json(silent=True) or {}

    skills = data.get("skills") or []
    level = data.get("level") or "Beginner"

    if level not in ALLOWED_LEVELS:
        level = "Beginner"

    clean_skills = []
    seen = set()
    for raw in skills:
        name = (raw or "").strip()
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        clean_skills.append(name)

    with db_cursor(commit=True) as cursor:
        skill_ids = []
        for name in clean_skills:
            cursor.execute("SELECT id FROM skills WHERE name = %s", (name,))
            row = cursor.fetchone()

            if row:
                skill_ids.append(row["id"])
            else:
                cursor.execute("INSERT INTO skills (name) VALUES (%s)", (name,))
                skill_ids.append(cursor.lastrowid)

        cursor.execute("DELETE FROM student_skills WHERE user_id = %s", (g.user_id,))

        for skill_id in skill_ids:
            cursor.execute(
                "INSERT INTO student_skills (user_id, skill_id) VALUES (%s, %s)",
                (g.user_id, skill_id),
            )

        cursor.execute(
            "UPDATE users SET skill_level = %s WHERE id = %s",
            (level, g.user_id),
        )

    return jsonify({"skills": clean_skills, "level": level})
