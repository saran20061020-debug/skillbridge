from flask import Blueprint, request, jsonify, g

from db import db_cursor
from auth_utils import login_required

profile_bp = Blueprint("profile", __name__)


def _get_user_skills(cursor, user_id):
    cursor.execute("""
        SELECT s.name FROM student_skills ss
        JOIN skills s ON s.id = ss.skill_id
        WHERE ss.user_id = %s
        ORDER BY s.name
    """, (user_id,))
    return [row["name"] for row in cursor.fetchall()]


def _get_domain_result(cursor, user_id):
    cursor.execute("""
        SELECT d.name, d.icon, udr.match_percent
        FROM user_domain_results udr
        JOIN domains d ON d.id = udr.domain_id
        WHERE udr.user_id = %s
    """, (user_id,))
    return cursor.fetchone()


@profile_bp.route("", methods=["GET"])
@login_required
def get_profile():
    with db_cursor() as cursor:
        cursor.execute("""
            SELECT name, email, phone, location, college, department,
                   year, graduation_year, skill_level
            FROM users WHERE id = %s
        """, (g.user_id,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "User not found."}), 404

        skills = _get_user_skills(cursor, g.user_id)
        domain_result = _get_domain_result(cursor, g.user_id)

    payload = {
        "name": user["name"],
        "email": user["email"],
        "phone": user["phone"] or "",
        "location": user["location"] or "",
        "college": user["college"] or "",
        "department": user["department"] or "",
        "year": user["year"] or "",
        "graduation_year": user["graduation_year"] or "",
        "skill_level": user["skill_level"] or "Beginner",
        "skills": skills,
        "domain_result": None,
    }

    if domain_result:
        payload["domain_result"] = {
            "name": domain_result["name"],
            "icon": domain_result["icon"],
            "match_percent": domain_result["match_percent"],
        }

    return jsonify(payload)


@profile_bp.route("", methods=["PUT"])
@login_required
def update_profile():
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()

    if not name or not email:
        return jsonify({"error": "Name and email are required."}), 400

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "SELECT id FROM users WHERE email = %s AND id != %s",
            (email, g.user_id),
        )
        if cursor.fetchone():
            return jsonify({"error": "Another account already uses this email."}), 409

        cursor.execute("""
            UPDATE users SET
                name = %s, email = %s, phone = %s, location = %s,
                college = %s, department = %s, year = %s, graduation_year = %s
            WHERE id = %s
        """, (
            name,
            email,
            (data.get("phone") or "").strip(),
            (data.get("location") or "").strip(),
            (data.get("college") or "").strip(),
            (data.get("department") or "").strip(),
            (data.get("year") or "").strip(),
            (data.get("graduation") or "").strip(),
            g.user_id,
        ))

    return jsonify({"message": "Profile updated."})
