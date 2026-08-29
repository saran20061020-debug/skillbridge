# SkillBridge

Academia × Industry platform: students build a profile, map their
skills, get an AI-style "Find My Domain" recommendation, and see
opportunities (internships/projects/jobs) ranked by skill match.

```
skillbridge/
├── frontend/          Static site (HTML/CSS/vanilla JS) — served by Flask
│   ├── index.html      Public landing page
│   ├── login.html / register.html
│   ├── dashboard.html   (auth required)
│   ├── profile.html     (auth required)
│   ├── skills.html      (auth required)
│   ├── domain.html      (auth required)
│   ├── opportunities.html (auth required)
│   ├── api.js           Fetch wrapper + Auth/localStorage helpers
│   └── *.css
└── backend/           Python (Flask) REST API + MySQL
    ├── app.py           App entry point (serves frontend + /api/*)
    ├── db.py            MySQL connection helper (PyMySQL)
    ├── auth_utils.py    Password hashing + JWT auth decorator
    ├── matching.py      Skill-match percentage calculation
    ├── schema.sql        Database schema + seed data
    ├── requirements.txt
    ├── .env.example
    └── routes/
        ├── auth.py          POST /api/auth/register, /api/auth/login
        ├── profile.py       GET/PUT /api/profile
        ├── skills.py        GET /api/skills/catalog, GET/PUT /api/skills
        ├── domain.py        POST /api/domain/analyze
        ├── opportunities.py GET /api/opportunities, GET/:id, POST /:id/apply
        └── dashboard.py     GET /api/dashboard
```

## 1. Set up MySQL

```bash
mysql -u root -p < backend/schema.sql+
```

This creates the `skillbridge` database, all tables, and seeds it with
a skill catalog, 4 career domains, and 8 sample opportunities.

## 2. Configure the backend

```bash
cd backend
cp .env.example .env
```

Edit `.env` and set `MYSQL_USER` / `MYSQL_PASSWORD` to match your
MySQL setup, and change `JWT_SECRET` to a random string.

## 3. Install dependencies & run

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The app serves **both** the frontend and the API from one process:

- Site: http://localhost:5000
- API base: http://localhost:5000/api

Open http://localhost:5000, click **Get Started** to register a new
student account, then explore the dashboard, skill mapping, domain
finder and opportunities pages.

## How matching works

- **Opportunity match %** = (your skills ∩ opportunity's required
  skills) ÷ (opportunity's required skills), rounded to a percent.
- **Overall match** (dashboard/opportunities banner) = average match
  percent across all active opportunities.
- **Skill gap** = skills required by opportunities that you don't
  have yet, ranked by how many opportunities need them.
- **Domain analysis** scores each of the 4 domains the same way
  against the skills you pick on the "Find My Domain" page, with a
  +15% bonus if your stated interest matches that domain. The
  highest-scoring domain is returned and saved to your profile.

## Notes

- Auth uses a JWT bearer token stored in `localStorage` on the
  frontend (`Auth.setSession` / `Auth.getToken` in `api.js`), sent as
  `Authorization: Bearer <token>` on every API call.
- Passwords are hashed with Werkzeug's `generate_password_hash`
  (scrypt) — never stored in plain text.
- All authenticated pages call `Auth.requireLogin()` on load and
  redirect to `login.html` if there's no token.
- To add more skills/opportunities/domains later, insert rows into
  the `skills`, `opportunities`/`opportunity_skills`, or
  `domains`/`domain_skills` tables — no code changes needed.
