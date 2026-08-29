from flask import Blueprint, request, jsonify, g

from db import db_cursor
from auth_utils import login_required
from matching import compute_match_percent

domain_bp = Blueprint("domain", __name__)

INTEREST_BONUS = 15


@domain_bp.route("/analyze", methods=["POST"])
@login_required
def analyze_domain():
    data = request.get_json(silent=True) or {}

    selected_skills = [s for s in (data.get("skills") or []) if s]
    interest = data.get("interest")

    if not selected_skills:
        return jsonify({"error": "Please select at least one skill."}), 400

    with db_cursor(commit=True) as cursor:
        cursor.execute("SELECT id, name, icon, interest_tag, description FROM domains")
        domains = cursor.fetchall()

        if not domains:
            return jsonify({"error": "No domains configured yet."}), 500

        best = None

        for domain in domains:
            cursor.execute("""
                SELECT s.name FROM domain_skills ds
                JOIN skills s ON s.id = ds.skill_id
                WHERE ds.domain_id = %s
            """, (domain["id"],))
            domain_skills = [row["name"] for row in cursor.fetchall()]

            base_percent = compute_match_percent(selected_skills, domain_skills)
            bonus = INTEREST_BONUS if interest and domain["interest_tag"] == interest else 0
            percent = min(100, base_percent + bonus)

            candidate = {
                "id": domain["id"],
                "name": domain["name"],
                "icon": domain["icon"],
                "description": domain["description"],
                "match_percent": percent,
                "recommended_skills": domain_skills,
            }

            if best is None or percent > best["match_percent"]:
                best = candidate

        # Remember the result so the profile page can show it later.
        cursor.execute("""
            INSERT INTO user_domain_results (user_id, domain_id, match_percent)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                domain_id = VALUES(domain_id),
                match_percent = VALUES(match_percent)
        """, (g.user_id, best["id"], best["match_percent"]))

    return jsonify({
        "domain": best["name"],
        "icon": best["icon"],
        "match_percent": best["match_percent"],
        "description": best["description"],
        "recommended_skills": best["recommended_skills"][:6],
    })
