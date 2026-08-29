from flask import Blueprint, jsonify, g

from db import db_cursor
from auth_utils import login_required
from matching import compute_match_percent

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("", methods=["GET"])
@login_required
def get_dashboard():
    with db_cursor() as cursor:
        cursor.execute("SELECT name, department FROM users WHERE id = %s", (g.user_id,))
        user = cursor.fetchone()

        cursor.execute("""
            SELECT s.name FROM student_skills ss
            JOIN skills s ON s.id = ss.skill_id
            WHERE ss.user_id = %s
            ORDER BY s.name
        """, (g.user_id,))
        user_skills = [row["name"] for row in cursor.fetchall()]

        cursor.execute("""
            SELECT id, company_name, title, type
            FROM opportunities WHERE is_active = 1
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

    scored = []
    for opp in opportunities:
        skills = skills_by_opp.get(opp["id"], [])
        match_percent = compute_match_percent(user_skills, skills)
        scored.append({
            "id": opp["id"],
            "company_name": opp["company_name"],
            "title": opp["title"],
            "type": opp["type"],
            "skills": skills,
            "match_percent": match_percent,
        })

    scored.sort(key=lambda o: o["match_percent"], reverse=True)

    overall_match = (
        round(sum(o["match_percent"] for o in scored) / len(scored)) if scored else 0
    )

    # Skills required by opportunities that the student doesn't have yet,
    # ranked by how many opportunities call for them.
    user_skills_lower = {s.lower() for s in user_skills}
    gap_counts = {}
    for skills in skills_by_opp.values():
        for skill in skills:
            if skill and skill.lower() not in user_skills_lower:
                gap_counts[skill] = gap_counts.get(skill, 0) + 1

    total_opps = len(opportunities) or 1
    skill_gap = sorted(
        [
            {
                "skill": skill,
                "opportunities_requiring": count,
                "gap_percent": round(count / total_opps * 100),
            }
            for skill, count in gap_counts.items()
        ],
        key=lambda item: item["opportunities_requiring"],
        reverse=True,
    )[:5]

    return jsonify({
        "name": user["name"] if user else "Student",
        "department": (user["department"] if user else "") or "",
        "overall_match_percent": overall_match,
        "skills_count": len(user_skills),
        "skills": user_skills,
        "opportunities_found": len(scored),
        "top_opportunities": scored[:3],
        "skill_gap": skill_gap,
    })
