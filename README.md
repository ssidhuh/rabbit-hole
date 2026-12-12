# Rabbit Hole

Rabbit Hole is a research-exploration web application. A user starts from one topic,
follows connections between ideas, generates source-backed articles from academic and
web research APIs, and keeps a personal record of the path they took (saved articles,
highlights and notes, ordered "journeys" and an exploration history).

- **Live application (Render):** https://rabbit-hole-h4sh.onrender.com
- **Repository:** https://github.com/ssidhuh/rabbit-hole

> The free Render instance sleeps when idle, so the first request can take up to a minute.

## Features

| Area | What it does |
|------|--------------|
| Explore | Curated topics plus new topics discovered live from the Wikipedia REST API |
| Research search | Queries Tavily (web), OpenAlex and Crossref (academic) from the back end |
| Article generation | Groq LLM (OpenRouter fallback) writes an article citing only the retrieved sources `[S1]…` |
| Reader | Highlight, underline and annotate passages (saved with AJAX, no page reload) |
| Library | Save / remove articles |
| Journeys | Ordered reading paths of topics and articles; begin from step one |
| History | Date-grouped timeline of visited topics and opened articles; can be cleared |
| Dashboard | Overview of saved items, notes, journeys and recent topics |
| Accounts | E-mail/password registration with e-mail verification (sent via Brevo HTTPS API on Render), Google OAuth sign-in, guest mode (stored in `localStorage`) |
| Profile | Change display name, change or set password or delete account  |

## Technology

- **Back end:** Python 3, Flask 3 (Blueprints), Flask-SQLAlchemy ORM, Jinja2 templates
- **Database:** PostgreSQL (psycopg 3) — 13 related tables (full schema in `database/schema.sql`)
- **Auth:** Flask-Bcrypt (cost factor 12), Authlib (Google OpenID Connect), itsdangerous signed e-mail tokens
- **Front end:** HTML5, CSS3 (Flexbox/Grid, media queries), vanilla JavaScript (Fetch API)
- **Deployment:** Render (gunicorn) with a Render PostgreSQL database

## Database schema

```
users ──< saved_articles >── articles >── topics
  │                            │  ▲          ▲  ▲
  ├──< annotations >───────────┘  │          │  │
  ├──< journeys ──< journey_steps ┴──────────┘  │
  ├──< search_history                           │
  ├──< topic_visits >───────────────────────────┤
  └──< article_visits >── articles
articles ──< article_sources >── research_sources
topics ──< topic_connections >── topics
```

## Security measures

- Passwords hashed with **bcrypt, cost factor 12** (2^12 rounds); never stored in plain text
- Password rules: minimum 8 characters, letters plus numbers/symbols, max 72 bytes (bcrypt limit)
- **CSRF token** on every POST form and AJAX request
- Session cookie: `HttpOnly`, `SameSite=Lax`, `Secure` on HTTPS, 7-day lifetime; session cleared on login (prevents session fixation)
- Login throttling: 5 failed attempts → 5-minute lockout; constant-time response for unknown e-mails
- Open-redirect protection on `?next=` URLs
- Ownership checks on every journey/annotation query (`filter_by(id=…, user_id=…)`)
- Security headers: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, HSTS on HTTPS
- Secrets loaded from environment variables, `.env` excluded from Git

## SEO

Unique `<title>` and meta descriptions, canonical URLs, Open Graph tags, JSON-LD
structured data, dynamic `/sitemap.xml`, `/robots.txt`, and `X-Robots-Tag: noindex`
on private pages (dashboard, library, history, journeys, auth).

## Running locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill in your own values
python app.py               # http://127.0.0.1:5001
```

Tables are created automatically on first start (`db.create_all()`).
Set `FLASK_DEBUG=1` in `.env` for the debugger during development.
