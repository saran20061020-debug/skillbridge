"""
Shared skill-matching logic used by the dashboard, opportunities
and domain-analysis endpoints.
"""


def compute_match_percent(user_skills, required_skills):
    """
    Percentage of `required_skills` that appear in `user_skills`
    (case-insensitive). Returns an int 0-100.
    """

    required = {s.strip().lower() for s in required_skills if s}
    if not required:
        return 0

    user = {s.strip().lower() for s in user_skills if s}
    overlap = required & user

    return round(len(overlap) / len(required) * 100)
