from flask import Blueprint, jsonify, g

from db import db_cursor
from auth_utils import login_required
from matching import compute_match_percent

opportunities_bp = Blueprint("opportunities", __name__)


def _get_user_skills(cursor, user_id):
    cursor.execute("""
        SELECT s.name FROM student_skills ss
        JOIN skills s ON s.id = ss.skill_id
        WHERE ss.user_id = %s
    """, (user_id,))
    return [row["name"] for row in cursor.fetchall()]


def _load_opportunities(cursor, user_id):
    cursor.execute("""
        SELECT id, company_name, title, type, location, description
        FROM opportunities WHERE is_active = 1 ORDER BY id
    """)
    opportunities = cursor.fetchall()

    cursor.execute("SELECT opportunity_id, skill_id FROM opportunity_skills")
    opp_skill_rows = cursor.fetchall()

    cursor.execute("SELECT id, name FROM skills")
    skill_names = {row["id"]: row["name"] for row in cursor.fetchall()}

    skills_by_opp = {}
    for row in opp_skill_rows:
        skills_by_opp.setdefault(row["opportunity_id"], []).append(
            skill_names.get(row["skill_id"])
        )

    cursor.execute(
        "SELECT opportunity_id FROM applications WHERE user_id = %s", (user_id,)
    )
    applied_ids = {row["opportunity_id"] for row in cursor.fetchall()}

    user_skills = _get_user_skills(cursor, user_id)

    result = []
    for opp in opportunities:
        skills = skills_by_opp.get(opp["id"], [])
        match_percent = compute_match_percent(user_skills, skills)
        result.append({
            "id": opp["id"],
            "company_name": opp["company_name"],
            "title": opp["title"],
            "type": opp["type"],
            "location": opp["location"],
            "description": opp["description"],
            "skills": skills,
            "match_percent": match_percent,
            "applied": opp["id"] in applied_ids,
        })

    result.sort(key=lambda o: o["match_percent"], reverse=True)
    return result


@opportunities_bp.route("", methods=["GET"])
@login_required
def list_opportunities():
    with db_cursor() as cursor:
        opportunities = _load_opportunities(cursor, g.user_id)

    overall = (
        round(sum(o["match_percent"] for o in opportunities) / len(opportunities))
        if opportunities else 0
    )

    return jsonify({
        "opportunities": opportunities,
        "overall_match_percent": overall,
    })


@opportunities_bp.route("/<int:opportunity_id>", methods=["GET"])
@login_required
def get_opportunity(opportunity_id):
    with db_cursor() as cursor:
        opportunities = _load_opportunities(cursor, g.user_id)

    match = next((o for o in opportunities if o["id"] == opportunity_id), None)

    if not match:
        return jsonify({"error": "Opportunity not found."}), 404

    return jsonify(match)


@opportunities_bp.route("/<int:opportunity_id>/apply", methods=["POST"])
@login_required
def apply_opportunity(opportunity_id):
    with db_cursor(commit=True) as cursor:
        cursor.execute("SELECT id FROM opportunities WHERE id = %s", (opportunity_id,))
        if not cursor.fetchone():
            return jsonify({"error": "Opportunity not found."}), 404

        cursor.execute("""
            INSERT IGNORE INTO applications (user_id, opportunity_id)
            VALUES (%s, %s)
        """, (g.user_id, opportunity_id))

    return jsonify({"message": "Application submitted."})
