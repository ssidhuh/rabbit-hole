from auth import auth
import os
import json
import re
import random
import ssl
import certifi

import hmac
import secrets

from sqlalchemy import URL, text
from datetime import date, datetime, timedelta
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from flask import (
    Flask, render_template, request, session,
    redirect, url_for, flash, jsonify, Response
)

from dotenv import load_dotenv

from models import (
    User, Topic, TopicVisit, SearchHistory, Article, SavedArticle,
    Annotation, Journey, JourneyStep, ArticleSource,
    TopicConnection, ArticleVisit
)

from extensions import db, bcrypt, oauth
from services.research_service import search_all_sources
from services.article_service import create_article


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

# SEO URLs use APP_BASE_URL when configured. For a temporary university
# deployment, this can be the current Cloudflare tunnel URL. If it changes,
# update .env; no permanent domain is required.
app.config["SEO_BASE_URL"] = os.getenv("APP_BASE_URL", "").strip().rstrip("/")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")


# --------------------------------------------------
# SESSION AND PASSWORD SECURITY SETTINGS
# --------------------------------------------------

# Render serves the app over HTTPS, so the session cookie is only sent over
# HTTPS there. Render sets the RENDER variable automatically. Locally
# (http://127.0.0.1) the flag must stay off, otherwise the browser drops the
# session cookie and login, sign-up and all forms stop working.
_running_on_https = bool(os.getenv("RENDER"))

app.config.update(
    # JavaScript cannot read the session cookie (protects against XSS theft).
    SESSION_COOKIE_HTTPONLY=True,
    # The cookie is not sent on cross-site POST requests (CSRF defence in depth).
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=_running_on_https,
    # Signed-in sessions expire after 7 days of inactivity.
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    # bcrypt cost factor 12 = 2^12 key-expansion rounds. This is the
    # recommended work factor; it is also passed explicitly in auth.py.
    BCRYPT_LOG_ROUNDS=12,
)


database_url = os.getenv("DATABASE_URL")

if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
else:
    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "rabbit_hole")
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


db.init_app(app)

# Create missing database tables
with app.app_context():
    db.create_all()

    # db.create_all() does not alter tables that already exist, so the
    # case-insensitive unique rule for e-mail addresses is added separately.
    # IF NOT EXISTS makes this safe to run on every start-up.
    if db.engine.dialect.name == "postgresql":
        try:
            with db.engine.begin() as connection:
                connection.execute(text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS uq_users_email_lower "
                    "ON users (lower(email))"
                ))
        except Exception:
            app.logger.warning(
                "Could not create the unique e-mail index. Check for "
                "duplicate e-mail addresses in the users table."
            )

bcrypt.init_app(app)
oauth.init_app(app)





oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url=(
        "https://accounts.google.com/"
        ".well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid email profile"
    }
)

app.register_blueprint(auth)


# --------------------------------------------------
# CSRF PROTECTION
# Every POST form carries a random token that is also stored in the
# signed session. A forged request from another site cannot know the
# token, so it is rejected before any database change happens.
# --------------------------------------------------

CSRF_SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}


def generate_csrf_token():
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": generate_csrf_token}


@app.before_request
def verify_csrf_token():
    if request.method in CSRF_SAFE_METHODS:
        return None

    expected = session.get("_csrf_token")
    submitted = (
        request.form.get("csrf_token")
        or request.headers.get("X-CSRFToken")
    )

    if expected and submitted and hmac.compare_digest(expected, submitted):
        return None

    app.logger.warning("CSRF check failed for %s", request.path)
    message = "Your session expired. Please refresh the page and try again."

    if request.accept_mimetypes.best == "application/json":
        return jsonify({"success": False, "message": message}), 400

    flash(message, "error")
    return redirect(request.referrer or url_for("home"))


# --------------------------------------------------
# SECURITY HEADERS
# --------------------------------------------------

@app.after_request
def apply_security_headers(response):
    # Stop browsers guessing content types (MIME sniffing attacks).
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    # Stop other sites embedding Rabbit Hole in a frame (clickjacking).
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    # Do not leak full URLs to external research sources.
    response.headers.setdefault(
        "Referrer-Policy", "strict-origin-when-cross-origin"
    )
    if _running_on_https:
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000"
        )
    return response


# --------------------------------------------------
# ERROR PAGES
# --------------------------------------------------

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(error):
    db.session.rollback()
    return render_template(
        "404.html",
        error_title="Something went wrong on our side.",
        error_message="Please try again in a moment."
    ), 500


# --------------------------------------------------
# SAMPLE TOPIC DATA
# --------------------------------------------------

TOPICS = [
    {
        "slug": "artificial-intelligence",
        "title": "Artificial Intelligence",
        "category": "Technology",
        "summary": (
            "The project of building machines that perform "
            "tasks we associate with intelligence — reasoning, "
            "perceiving, learning, and deciding."
        ),
        "description": (
            "Explore how machines learn, recognise patterns, "
            "and solve complex problems."
        ),
        "read_time": 6,
        "source": "Encyclopaedia Britannica",
        "connections": [
            "Machine Learning",
            "Neural Networks",
            "Deep Learning",
            "Natural Language Processing",
            "Large Language Models",
            "Event Horizon Telescope",
            "Black Holes",
            "Gravitational Waves",
            "General Relativity"
        ],
    },
    {
        "slug": "machine-learning",
        "title": "Machine Learning",
        "category": "Technology",
        "summary": (
            "A family of methods that improve at a task by "
            "extracting patterns from examples rather than "
            "following hand-written instructions."
        ),
        "description": (
            "Explore the methods that allow computers "
            "to learn patterns from data."
        ),
        "read_time": 5,
        "source": "Wikipedia",
        "connections": [
            "Artificial Intelligence",
            "Neural Networks",
            "Deep Learning",
            "Natural Language Processing",
            "Large Language Models",
            "Black Holes",
            "General Relativity",
            "Gravitational Waves",
            "Event Horizon Telescope",
            "Shipwreck Archaeology"
        ],
    },
    {
        "slug": "black-holes",
        "title": "Black Holes",
        "category": "Science",
        "summary": (
            "Regions where gravity has won completely. "
            "Stellar remnants, galactic monsters, "
            "and the information paradox."
        ),
        "description": (
            "Explore regions of space where gravity is so "
            "strong that even light cannot escape."
        ),
        "read_time": 6,
        "source": "NASA Science",
        "connections": [
            "General Relativity",
            "Event Horizon Telescope",
            "Gravitational Waves",
            "Artificial Intelligence",
            "Machine Learning",
            "Neural Networks"
        ],
    },
    {
        "slug": "ancient-rome",
        "title": "Ancient Rome",
        "category": "History",
        "summary": (
            "Discover the civilisation, engineering, culture, "
            "and events that shaped the Roman Empire."
        ),
        "description": (
            "Explore the Roman world, its engineering, "
            "culture, and legacy."
        ),
        "read_time": 5,
        "source": "Encyclopaedia Britannica",
        "connections": [
            "Roman Engineering",
            "Roman Architecture",
            "The Roman Empire",
            "The Titanic"
        ],
    },
    {
        "slug": "the-titanic",
        "title": "The Titanic",
        "category": "History",
        "summary": (
            "The largest moving object ever built at the time, "
            "gone in two hours and forty minutes."
        ),
        "description": (
            "Explore the ship, its engineering, "
            "its passengers, and the disaster."
        ),
        "read_time": 6,
        "source": "Encyclopaedia Britannica",
        "connections": [
            "Marine Engineering",
            "Shipwreck Archaeology",
            "Oceanography",
            "Roman Engineering"
        ],
    },
    {
        "slug": "marine-engineering",
        "title": "Marine Engineering",
        "category": "Technology",
        "summary": (
            "Machinery that must work in salt water, "
            "constant motion, with no external support "
            "and no way to stop and fix it."
        ),
        "description": (
            "Explore propulsion, redundancy, and the "
            "engineering that keeps ships moving."
        ),
        "read_time": 5,
        "source": "Sample content",
        "connections": [
            "The Titanic",
            "Shipwreck Archaeology",
            "Oceanography",
            "Roman Engineering"
        ],
    },
]


EXTRA_TOPICS = {
    "Deep Learning": "machine-learning",
    "Neural Networks": "machine-learning",
    "Natural Language Processing": "machine-learning",
    "Large Language Models": "artificial-intelligence",
    "Gravitational Waves": "black-holes",
    "General Relativity": "black-holes",
    "Event Horizon Telescope": "black-holes",
    "Roman Engineering": "ancient-rome",
    "Roman Architecture": "ancient-rome",
    "The Roman Empire": "ancient-rome",
    "Shipwreck Archaeology": "the-titanic",
    "Oceanography": "marine-engineering",
}


# --------------------------------------------------
# WIKIPEDIA SEARCH
# --------------------------------------------------

def search_wikipedia(query, limit=21):
    """Search Wikipedia through Flask and return topic metadata."""

    if not query or not query.strip():
        return []

    params = urlencode({
        "q": query.strip(),
        "limit": min(max(limit, 1), 30),
    })

    api_url = (
        "https://en.wikipedia.org/w/rest.php/v1/search/page?"
        + params
    )

    request_object = Request(
        api_url,
        headers={
            "User-Agent": (
                "RabbitHoleStudentProject/1.0 "
                "(educational use)"
            )
        },
    )

    try:
        with urlopen(
            request_object,
            timeout=8,
            context=ssl.create_default_context(cafile=certifi.where()) 
        ) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        results = []

        for page in data.get("pages", []):
            title = page.get("title", "")

            if not title:
                continue

            results.append({
                "title": title,
                "summary": (
                    page.get("description")
                    or page.get("excerpt", "")
                ),
                "image": (
                    page.get("thumbnail", {}).get("url")
                    if page.get("thumbnail")
                    else None
                ),
                "source": "Wikipedia",
                "source_url": (
                    "https://en.wikipedia.org/wiki/"
                    + quote(title.replace(" ", "_"))
                ),
            })

        return results

    except Exception as error:
        app.logger.warning(
            "Wikipedia search failed: %s",
            error
        )
        return []


def find_topic(slug):
    return next(
        (topic for topic in TOPICS if topic["slug"] == slug),
        None
    )
def _topic_slug(title):
    """Create a URL-friendly slug from a topic title."""
    slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")
    return slug[:140]


def _get_or_create_database_topic(topic_data):
    """Find or create the database record for a topic."""

    title = topic_data["title"].strip()
    slug = topic_data.get("slug") or _topic_slug(title)

    topic = Topic.query.filter_by(slug=slug).first()

    if topic:
        return topic

    topic = Topic(
        slug=slug,
        title=title[:200],
        category=topic_data.get("category", "Discovery"),
        summary=(
            topic_data.get("summary")
            or topic_data.get("description")
            or f"Explore the ideas connected to {title}."
        ),
        description=topic_data.get("description"),
        source=topic_data.get("source", "Wikipedia")
    )

    db.session.add(topic)
    db.session.flush()

    return topic


def _topic_dictionary(database_topic):
    """Convert a database topic into the structure used by templates."""

    connections = (
        TopicConnection.query
        .filter_by(topic_id=database_topic.id)
        .all()
    )

    return {
        "slug": database_topic.slug,
        "title": database_topic.title,
        "category": database_topic.category,
        "summary": database_topic.summary,
        "description": (
            database_topic.description
            or database_topic.summary
        ),
        "read_time": 5,
        "source": database_topic.source or "Rabbit Hole discovery",
        "connections": [
            connection.connected_topic.title
            for connection in connections
            if connection.connected_topic
        ]
    }

def get_topic_url(topic_name):
    slug = EXTRA_TOPICS.get(topic_name)

    if not slug:
        slug = next(
            (
                topic["slug"]
                for topic in TOPICS
                if topic["title"].casefold()
                == topic_name.casefold()
            ),
            None
        )

    if slug:
        return url_for("topic_page", slug=slug)

    # Also resolve topics discovered and stored in the database.
    database_topic = Topic.query.filter(
        db.func.lower(Topic.title) == topic_name.casefold()
    ).first()

    if database_topic:
        return url_for("topic_page", slug=database_topic.slug)

    return url_for("search", q=topic_name)


# --------------------------------------------------
# HISTORY PRESENTATION HELPERS
# --------------------------------------------------

@app.template_filter("relative_time")
def relative_time(value):
    """Format a stored UTC timestamp"""
    if not value:
        return "time unavailable"

    now = datetime.utcnow()
    if value.tzinfo is not None:
        value = value.replace(tzinfo=None)
    seconds = max(0, int((now - value).total_seconds()))

    if seconds < 60:
        return "just now"
    if seconds < 3600:
        minutes = max(1, seconds // 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    if seconds < 86400:
        hours = max(1, seconds // 3600)
        return f"about {hours} hour{'s' if hours != 1 else ''} ago"
    if seconds < 604800:
        days = max(1, seconds // 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    if seconds < 2592000:
        weeks = max(1, seconds // 604800)
        return f"{weeks} week{'s' if weeks != 1 else ''} ago"
    if seconds < 31536000:
        months = max(1, seconds // 2592000)
        return f"{months} month{'s' if months != 1 else ''} ago"
    years = max(1, seconds // 31536000)
    return f"{years} year{'s' if years != 1 else ''} ago"


# --------------------------------------------------
# SHARED TEMPLATE VALUES
# --------------------------------------------------

@app.context_processor
def inject_shared_template_values():
    return {
        "current_user": session.get("user"),
        "guest_mode_active": (
            bool(session.get("guest_mode"))
            and not bool(session.get("user_id"))
        ),
        "get_topic_url": get_topic_url,
        "seo_base_url": (
            app.config.get("SEO_BASE_URL")
            or request.url_root.rstrip("/")
        ),
        "active_nav": (
            "history"
            if request.endpoint == "history_page"
            else (
                "library"
                if request.endpoint == "my_library"
                else (
                "journeys"
                if request.endpoint in {"my_journeys", "journey_detail"}
                else (
                    "explore"
                if request.endpoint in {
                    "explore", "search", "topic_page",
                    "article_overview", "article_page"
                }
                    else (
                         "dashboard"
                         if request.endpoint == "dashboard"
                        else "home"
                    )
                )
            )
        )
        ),
    }
# --------------------------------------------------
# SEO: ROBOTS, SITEMAP AND INDEXING RULES
# --------------------------------------------------

@app.after_request
def apply_search_engine_indexing_rules(response):
    """Prevent private, transactional and search pages from being indexed."""
    endpoint = request.endpoint or ""
    noindex_endpoints = {
        "profile_settings", "my_library", "history_page",
        "clear_history", "dashboard", "my_journeys",
        "journey_detail", "begin_journey", "create_journey",
        "edit_journey", "delete_journey", "add_topic_to_journey",
        "search", "continue_as_guest", "logout",
        "toggle_saved_article", "add_article_to_journey",
        "save_article_annotation", "delete_article_annotation",
        "generate_article_route", "discover_topics",
    }

    if endpoint in noindex_endpoints or endpoint.startswith("auth."):
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"

    return response


@app.route("/robots.txt")
def robots_txt():
    base_url = (
        app.config.get("SEO_BASE_URL")
        or request.url_root.rstrip("/")
    )
    content = "\n".join([
        "User-agent: *",
        "Allow: /",
        # Keep noindex pages crawlable so search engines can see their
        # X-Robots-Tag response header. Only block internal API endpoints.
        "Disallow: /api/",
        f"Sitemap: {base_url}/sitemap.xml",
        "",
    ])
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    """Build a sitemap from public pages and currently stored public content."""
    from xml.etree.ElementTree import Element, SubElement, tostring
    from xml.sax.saxutils import escape

    base_url = (
        app.config.get("SEO_BASE_URL")
        or request.url_root.rstrip("/")
    )
    urlset = Element("urlset", {
        "xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"
    })

    def add_url(path, lastmod=None):
        loc = SubElement(urlset, "url")
        SubElement(loc, "loc").text = base_url + path
        if lastmod:
            if hasattr(lastmod, "date"):
                lastmod = lastmod.date()
            SubElement(loc, "lastmod").text = lastmod.isoformat()

    add_url("/")
    add_url("/explore")
    add_url("/help")

    # Include curated topics and database-discovered topics without duplicates.
    topic_dates = {}
    for topic in TOPICS:
        topic_dates[topic["slug"]] = None

    try:
        for topic in Topic.query.all():
            topic_dates[topic.slug] = topic.created_at
    except Exception:
        app.logger.exception("Could not load topics for sitemap")

    for slug, lastmod in sorted(topic_dates.items()):
        add_url(url_for("topic_page", slug=slug), lastmod)

    try:
        # Article has its own column called "query", which hides Flask-SQLAlchemy's
        # Article.query helper, so the session query API is used instead.
        public_articles = (
            db.session.query(Article)
            .order_by(Article.created_at.desc())
            .all()
        )
        for article in public_articles:
            # Only include article pages with a title and substantive public content.
            if not article.title or not (article.content or article.summary):
                continue
            add_url(url_for("article_page", article_id=article.id), article.created_at)
    except Exception:
        app.logger.exception("Could not load articles for sitemap")

    xml_bytes = tostring(urlset, encoding="utf-8", xml_declaration=True)
    return Response(xml_bytes, mimetype="application/xml")


# --------------------------------------------------
# HELP CENTRE
# --------------------------------------------------

@app.route("/help")
def help_centre():
    query = request.args.get("q", "").strip()

    return render_template(
        "help_centre.html",
        query=query
    )


# --------------------------------------------------
# PROFILE & SETTINGS
# --------------------------------------------------

@app.route("/profile", methods=["GET", "POST"])
def profile_settings():

    user_id = _require_login()

    # REGISTERED USER
    if user_id:

        user = db.session.get(User, user_id)

        if user is None:
            session.clear()
            flash("Please sign in again.", "error")
            return redirect(url_for("auth.login"))

        if request.method == "POST":

            display_name = request.form.get(
                "display_name", ""
            ).strip()

            if not display_name:
                flash("Display name cannot be empty.", "error")

            elif len(display_name) > 80:
                flash("Display name must be 80 characters or fewer.", "error")

            else:
                existing_user = User.query.filter(
                    User.username == display_name,
                    User.id != user.id
                ).first()

                if existing_user:
                    flash("That display name is already taken.", "error")

                else:
                    user.username = display_name
                    db.session.commit()

                    session["user"]["username"] = display_name

                    flash("Your profile has been updated.", "success")

                    return redirect(url_for("profile_settings"))

        return render_template(
            "profile.html",
            account_user=user,
            is_guest=False
        )

    # GUEST USER
    return render_template(
        "profile.html",
        account_user=None,
        is_guest=True
    )
# --------------------------------------------------
# MY LIBRARY
# --------------------------------------------------

@app.route("/library")
def my_library():
    user_id = _require_login()

    if not user_id:
        flash("Sign in to view your saved library.", "info")
        return redirect(url_for("auth.login", next=url_for("my_library")))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        flash("Please sign in again.", "error")
        return redirect(url_for("auth.login"))

    saved_items = (
        SavedArticle.query
        .filter_by(user_id=user_id)
        .order_by(SavedArticle.saved_at.desc())
        .all()
    )

    # Topics are shown when they are associated with an article the user saved.
    # This uses the existing relationships and does not require a database migration.
    saved_topics = []
    seen_topic_ids = set()
    for saved_item in saved_items:
        article = saved_item.article
        topic = article.topic if article else None
        if topic and topic.id not in seen_topic_ids:
            seen_topic_ids.add(topic.id)
            saved_topics.append({
                "topic": topic,
                "article": article,
                "saved_at": saved_item.saved_at,
            })

    return render_template(
        "library.html",
        saved_items=saved_items,
        saved_topics=saved_topics,
        account_user=user,
    )


# --------------------------------------------------
# HISTORY
# --------------------------------------------------

@app.route("/history")
def history_page():
    """Show the user's chronological topic-exploration timeline."""
    user_id = _require_login()

    if not user_id:
        flash("Sign in to view your history.", "info")
        return redirect(url_for("auth.login", next=url_for("history_page")))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        flash("Please sign in again.", "error")
        return redirect(url_for("auth.login"))

    topic_visits = (
        TopicVisit.query
        .filter_by(user_id=user_id)
        .order_by(TopicVisit.visited_at.desc())
        .all()
    )

    # Build the same date-grouped activity structure shown in the reference.
    history_items = []
    for visit in topic_visits:
        if not visit.topic:
            continue
        visited_at = visit.visited_at
        history_items.append({
            "id": visit.id,
            "title": visit.topic.title,
            "category": visit.topic.category or "Discovery",
            "visited_at": visited_at,
            "day_key": visited_at.date().isoformat() if visited_at else "unknown",
            "day_label": (
                visited_at.strftime("%A, %d %b %Y").upper()
                if visited_at else "DATE UNAVAILABLE"
            ),
            "url": url_for("topic_page", slug=visit.topic.slug),
        })

    # Articles opened directly (e.g. from search results) are shown too.
    article_visits = (
        ArticleVisit.query
        .filter_by(user_id=user_id)
        .order_by(ArticleVisit.visited_at.desc())
        .all()
    )
    for visit in article_visits:
        if not visit.article:
            continue
        visited_at = visit.visited_at
        history_items.append({
            "id": f"article-{visit.id}",
            "title": (visit.article.title or "Untitled article").replace("**", ""),
            "category": (
                visit.article.topic.category
                if visit.article.topic and visit.article.topic.category
                else "Article"
            ),
            "visited_at": visited_at,
            "day_key": visited_at.date().isoformat() if visited_at else "unknown",
            "day_label": (
                visited_at.strftime("%A, %d %b %Y").upper()
                if visited_at else "DATE UNAVAILABLE"
            ),
            "url": url_for("article_page", article_id=visit.article.id),
        })

    history_items.sort(
        key=lambda item: item["visited_at"] or datetime.min,
        reverse=True
    )

    return render_template(
        "history.html",
        history_items=history_items,
        account_user=user,
    )


@app.route("/history/clear", methods=["POST"])
def clear_history():
    """Clear topic-exploration history without touching saved items or notes."""
    user_id = _require_login()
    if not user_id:
        flash("Sign in to manage your history.", "info")
        return redirect(url_for("auth.login", next=url_for("history_page")))

    TopicVisit.query.filter_by(user_id=user_id).delete(synchronize_session=False)
    ArticleVisit.query.filter_by(user_id=user_id).delete(synchronize_session=False)
    db.session.commit()
    flash("Your exploration history has been cleared.", "success")
    return redirect(url_for("history_page"))


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    user_id = _require_login()

    # GUEST DASHBOARD
    if not user_id:
        return render_template(
            "dashboard.html",
            is_guest=True
        )

    # REGISTERED USER DASHBOARD
    user = db.session.get(User, user_id)

    if user is None:
        session.clear()
        flash("Please sign in again.", "error")
        return redirect(url_for("auth.login"))

    saved_articles = (
        SavedArticle.query
        .filter_by(user_id=user_id)
        .order_by(SavedArticle.saved_at.desc())
        .limit(6)
        .all()
    )

    journeys = (
        Journey.query
        .filter_by(user_id=user_id)
        .order_by(Journey.updated_at.desc())
        .all()
    )

    annotations = (
        Annotation.query
        .filter_by(user_id=user_id)
        .order_by(Annotation.created_at.desc())
        .limit(6)
        .all()
    )

    recent_topics = (
        TopicVisit.query
        .filter_by(user_id=user_id)
        .order_by(TopicVisit.visited_at.desc())
        .limit(6)
        .all()
    )

    return render_template(
        "dashboard.html",
        is_guest=False,
        account_user=user,
        saved_articles=saved_articles,
        journeys=journeys,
        annotations=annotations,
        recent_topics=recent_topics
    )



# --------------------------------------------------
# MY JOURNEYS
# --------------------------------------------------

@app.route("/journeys")
def my_journeys():
    """Show journeys belonging to the signed-in user."""
    user_id = _require_login()

    if not user_id:
        flash("Sign in to view and organise your journeys.", "info")
        return redirect(
            url_for(
                "auth.login",
                next=url_for("my_journeys")
            )
        )

    journeys = (
        Journey.query
        .filter_by(user_id=user_id)
        .order_by(Journey.updated_at.desc())
        .all()
    )

    return render_template(
        "journeys.html",
        journeys=journeys
    )


@app.route("/journeys/<int:journey_id>")
def journey_detail(journey_id):
    """Show one journey and its ordered topic/article steps."""
    user_id = _require_login()

    if not user_id:
        flash("Sign in to open your journeys.", "info")
        return redirect(
            url_for(
                "auth.login",
                next=url_for(
                    "journey_detail",
                    journey_id=journey_id
                )
            )
        )

    journey = Journey.query.filter_by(
        id=journey_id,
        user_id=user_id
    ).first_or_404()

    steps = (
        JourneyStep.query
        .filter_by(journey_id=journey.id)
        .order_by(JourneyStep.position.asc())
        .all()
    )

    available_topics = Topic.query.order_by(
        Topic.category.asc(), Topic.title.asc()
    ).all()

    return render_template(
        "journey_detail.html",
        journey=journey,
        steps=steps,
        available_topics=available_topics
    )


@app.route(
    "/journeys/<int:journey_id>/begin",
    methods=["POST"]
)
def begin_journey(journey_id):
    """Open the first item in a journey, in its saved order."""
    user_id = _require_login()

    if not user_id:
        flash("Sign in to begin a journey.", "info")
        return redirect(
            url_for(
                "auth.login",
                next=url_for(
                    "journey_detail",
                    journey_id=journey_id
                )
            )
        )

    journey = Journey.query.filter_by(
        id=journey_id,
        user_id=user_id
    ).first_or_404()

    first_step = (
        JourneyStep.query
        .filter_by(journey_id=journey.id)
        .order_by(JourneyStep.position.asc())
        .first()
    )

    if first_step is None:
        flash(
            "This journey is empty. Add an article or topic before beginning.",
            "info"
        )
        return redirect(
            url_for("journey_detail", journey_id=journey.id)
        )

    if first_step.article_id and first_step.article:
        return redirect(
            url_for(
                "article_page",
                article_id=first_step.article_id
            )
        )

    if first_step.topic_id and first_step.topic:
        first_article = (
            db.session.query(Article)
            .filter_by(topic_id=first_step.topic_id)
            .order_by(Article.created_at.desc())
            .first()
        )
        if first_article:
            return redirect(
                url_for("article_page", article_id=first_article.id)
            )
        return redirect(
            url_for("topic_page", slug=first_step.topic.slug)
        )

    flash(
        "The first item in this journey is no longer available.",
        "warning"
    )
    return redirect(
        url_for("journey_detail", journey_id=journey.id)
    )



@app.route("/journeys/new", methods=["POST"])
def create_journey():
    user_id = _require_login()
    if not user_id:
        return redirect(url_for("auth.login", next=url_for("my_journeys")))
    title = request.form.get("title", "").strip() or "New journey"
    journey = Journey(user_id=user_id, title=title[:200])
    db.session.add(journey)
    db.session.commit()
    return redirect(url_for("journey_detail", journey_id=journey.id))


@app.route("/journeys/<int:journey_id>/edit", methods=["POST"])
def edit_journey(journey_id):
    user_id = _require_login()
    if not user_id:
        return redirect(url_for("auth.login"))
    journey = Journey.query.filter_by(id=journey_id, user_id=user_id).first_or_404()
    title = request.form.get("title", "").strip()
    if not title:
        flash("Journey title cannot be empty.", "error")
    else:
        journey.title = title[:200]
        journey.updated_at = datetime.utcnow()
        db.session.commit()
        flash("Journey title updated.", "success")
    return redirect(url_for("journey_detail", journey_id=journey.id))


@app.route("/journeys/<int:journey_id>/delete", methods=["POST"])
def delete_journey(journey_id):
    user_id = _require_login()
    if not user_id:
        return redirect(url_for("auth.login"))
    journey = Journey.query.filter_by(id=journey_id, user_id=user_id).first_or_404()
    JourneyStep.query.filter_by(journey_id=journey.id).delete()
    db.session.delete(journey)
    db.session.commit()
    flash("Journey deleted.", "success")
    return redirect(url_for("my_journeys"))


@app.route("/journeys/<int:journey_id>/topics", methods=["POST"])
def add_topic_to_journey(journey_id):
    user_id = _require_login()
    if not user_id:
        return redirect(url_for("auth.login"))
    journey = Journey.query.filter_by(id=journey_id, user_id=user_id).first_or_404()
    topic_id = request.form.get("topic_id", type=int)
    topic = db.session.get(Topic, topic_id) if topic_id else None
    if topic is None:
        flash("Choose a valid topic to add.", "error")
        return redirect(url_for("journey_detail", journey_id=journey.id))
    if JourneyStep.query.filter_by(journey_id=journey.id, topic_id=topic.id).first():
        flash("That topic is already in this journey.", "info")
        return redirect(url_for("journey_detail", journey_id=journey.id))
    last_position = db.session.query(db.func.max(JourneyStep.position)).filter_by(
        journey_id=journey.id
    ).scalar()
    db.session.add(JourneyStep(
        journey_id=journey.id, topic_id=topic.id, article_id=None,
        position=(last_position or 0) + 1
    ))
    journey.updated_at = datetime.utcnow()
    db.session.commit()
    flash(f"Added “{topic.title}” to your journey.", "success")
    return redirect(url_for("journey_detail", journey_id=journey.id))


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    featured_topics = [
        {
            "title": "Marine Engineering",
            "category": "Technology",
            "read_time": 5,
            "summary": (
                "Machinery that must work in salt water, "
                "constant motion, with no external support "
                "and no way to stop and fix it. Propulsion, "
                "redundancy, and the ships that hold position "
                "without anchoring."
            ),
            "slug": "marine-engineering",
        },
        {
            "title": "Roman Engineering",
            "category": "History",
            "read_time": 5,
            "summary": (
                "The roads, bridges, aqueducts, and buildings "
                "that supported Roman cities and connected "
                "its territories."
            ),
            "slug": "ancient-rome",
        },
        {
            "title": "The Titanic",
            "category": "History",
            "read_time": 6,
            "summary": (
                "A ship remembered for its scale, "
                "its engineering, and the disaster "
                "that changed maritime safety."
            ),
            "slug": "the-titanic",
        },
    ]

    day_index = (
        date.today().toordinal() % len(featured_topics)
    )

    featured = featured_topics[day_index]

    return render_template(
        "index.html",
        topics=TOPICS,
        featured=featured,
    )


# --------------------------------------------------
# SEARCH
# --------------------------------------------------

@app.route("/search")
def search():

    query = request.args.get("q", "").strip()
    results = []
    error_message = None

    if query:
        user_id = session.get("user_id")
        if user_id:
            try:
                db.session.add(
                    SearchHistory(
                        user_id=user_id,
                        query=query[:300]
                    )
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
                app.logger.exception("Could not record search history")

        try:
            research_data = search_all_sources(
                query,
                max_results=5
            )

            research_results = research_data["results"]

            for item in research_results:

                title = (item.get("title") or "").strip()

                if not title:
                    continue

                content = (
                    item.get("content") or ""
                ).strip()

                if content:
                    summary = content[:350]

                    if len(content) > 350:
                        summary += "..."
                else:
                    summary = (
                        "Publication record available. "
                        "Open the source to view its details."
                    )

                results.append({
                    "title": title,
                    "summary": summary,
                    "description": summary,
                    "category": "Explore",
                    "read_time": 5,
                    "source": item.get(
                        "source",
                        "Research source"
                    ),
                    "source_url": item.get("url", ""),
                    "image": None,
                    "slug": None,
                })

            if not results:
                error_message = (
                    "We couldn't find research results "
                    "for this topic. Try another search."
                )

            if research_data["errors"] and not results:
                error_message = (
                    "The research providers are temporarily "
                    "unavailable. Please try again later."
                )

        except Exception as error:
            app.logger.exception("Search error: %s", error)

            error_message = (
                "Something went wrong while searching. "
                "Please try again."
            )

    return render_template(
        "search_results.html",
        query=query,
        results=results,
        error_message=error_message,
    )


# --------------------------------------------------
# ARTICLE HELPERS
# --------------------------------------------------

def _require_login():
    """Return the logged-in user's ID, or None for guests."""
    return session.get("user_id")


def _article_reading_time(article):
    words = len((article.content or "").split())
    return max(1, (words + 219) // 220)


def _article_overview_text(article):

    if article.summary and article.summary.strip():
        return article.summary.strip()

    for block in (article.content or "").split("\n\n"):

        cleaned = block.strip()

        if (
            cleaned
            and not cleaned.startswith("#")
            and not cleaned.startswith("|")
        ):
            cleaned = re.sub(r"[*_`>#]", "", cleaned)
            cleaned = re.sub(r"\[S\d+\]", "", cleaned)

            if cleaned:
                return (
                    cleaned[:420]
                    + ("…" if len(cleaned) > 420 else "")
                )

    return (
        "A research-based article assembled "
        "from the references listed below."
    )


def _article_reference_links(article_id):

    return ArticleSource.query.filter_by(
        article_id=article_id
    ).all()


def _get_related_articles(article):

    source_ids = [
        link.source_id
        for link in _article_reference_links(article.id)
    ]

    if not source_ids:
        return []

    related_ids = {
        link.article_id
        for link in ArticleSource.query.filter(
            ArticleSource.source_id.in_(source_ids),
            ArticleSource.article_id != article.id
        ).all()
    }

    if not related_ids:
        return []

    return (
        db.session.query(Article)
        .filter(Article.id.in_(related_ids))
        .order_by(Article.created_at.desc())
        .limit(6)
        .all()
    )


# --------------------------------------------------
# ARTICLE OVERVIEW PAGE
# --------------------------------------------------

@app.route("/article/<int:article_id>/overview")
def article_overview(article_id):

    article = db.session.get(Article, article_id)

    if article is None:
        return render_template("404.html"), 404

    user_id = _require_login()

    is_saved = False
    journeys = []

    if user_id:

        is_saved = SavedArticle.query.filter_by(
            user_id=user_id,
            article_id=article.id
        ).first() is not None

        journeys = (
            Journey.query
            .filter_by(user_id=user_id)
            .order_by(Journey.created_at.desc())
            .all()
        )

    related_articles = _get_related_articles(article)

    graph_nodes = [
        {
            "id": related.id,
            "title": related.title.replace("**", ""),
            "url": url_for(
                "article_overview",
                article_id=related.id
            )
        }
        for related in related_articles
    ]

    return render_template(
        "articles_overview.html",
        article=article,
        overview=_article_overview_text(article),
        reading_time=_article_reading_time(article),
        reference_count=len(article.research_sources),
        is_saved=is_saved,
        journeys=journeys,
        related_articles=related_articles,
        graph_nodes=graph_nodes
    )


# --------------------------------------------------
# SAVE / UNSAVE ARTICLE
# --------------------------------------------------

@app.route(
    "/article/<int:article_id>/save",
    methods=["POST"]
)
def toggle_saved_article(article_id):

    article = db.session.get(Article, article_id)

    if article is None:
        return render_template("404.html"), 404

    user_id = _require_login()

    if not user_id:

        flash(
            "Create an account or sign in to save articles.",
            "info"
        )

        return redirect(
            url_for(
                "auth.register",
                next=url_for(
                    "article_overview",
                    article_id=article.id
                )
            )
        )

    saved = SavedArticle.query.filter_by(
        user_id=user_id,
        article_id=article.id
    ).first()

    if saved:
        db.session.delete(saved)
        flash(
            "Article removed from your library.",
            "success"
        )
    else:
        db.session.add(
            SavedArticle(
                user_id=user_id,
                article_id=article.id
            )
        )
        flash(
            "Article saved to your library.",
            "success"
        )

    db.session.commit()

    if request.form.get("return_to") == "library":
        return redirect(url_for("my_library"))

    return redirect(
        url_for(
            "article_overview",
            article_id=article.id
        )
    )


# --------------------------------------------------
# ADD ARTICLE TO JOURNEY
# --------------------------------------------------

@app.route(
    "/article/<int:article_id>/journey",
    methods=["POST"]
)
def add_article_to_journey(article_id):

    article = db.session.get(Article, article_id)

    if article is None:
        return render_template("404.html"), 404

    user_id = _require_login()

    if not user_id:

        flash(
            "Create an account or sign in to add this "
            "article to a journey.",
            "info"
        )

        return redirect(
            url_for(
                "auth.register",
                next=url_for(
                    "article_overview",
                    article_id=article.id
                )
            )
        )

    journey_id = request.form.get(
        "journey_id",
        type=int
    )

    new_title = request.form.get(
        "new_journey_title",
        ""
    ).strip()

    if journey_id:

        journey = Journey.query.filter_by(
            id=journey_id,
            user_id=user_id
        ).first()

        if journey is None:
            flash(
                "Please choose one of your own journeys.",
                "error"
            )

            return redirect(
                url_for(
                    "article_overview",
                    article_id=article.id
                )
            )

    elif new_title:

        journey = Journey(
            user_id=user_id,
            title=new_title[:200]
        )

        db.session.add(journey)
        db.session.flush()

    else:

        flash(
            "Choose a journey or enter a name for a new one.",
            "error"
        )

        return redirect(
            url_for(
                "article_overview",
                article_id=article.id
            )
        )

    already_added = JourneyStep.query.filter_by(
        journey_id=journey.id,
        article_id=article.id
    ).first()

    if already_added:

        flash(
            "This article is already in that journey.",
            "info"
        )

        return redirect(
            url_for(
                "article_overview",
                article_id=article.id
            )
        )

    last_position = (
        db.session.query(
            db.func.max(JourneyStep.position)
        )
        .filter_by(journey_id=journey.id)
        .scalar()
    )

    db.session.add(
        JourneyStep(
            journey_id=journey.id,
            article_id=article.id,
            topic_id=None,
            position=(last_position or 0) + 1
        )
    )

    db.session.commit()

    flash(
        f"Added to “{journey.title}”.",
        "success"
    )

    return redirect(
        url_for(
            "article_overview",
            article_id=article.id
        )
    )


# --------------------------------------------------
# SAVE HIGHLIGHTS, UNDERLINES AND NOTES
# --------------------------------------------------

@app.route(
    "/article/<int:article_id>/annotations",
    methods=["POST"]
)
def save_article_annotation(article_id):
    article = db.session.get(Article, article_id)
    wants_json = request.accept_mimetypes.best == "application/json"

    if article is None:
        if wants_json:
            return jsonify({"success": False, "message": "Article not found."}), 404
        return render_template("404.html"), 404

    user_id = _require_login()
    if not user_id:
        if wants_json:
            return jsonify({"success": False, "message": "Please sign in to annotate this article."}), 401
        flash("Create an account or sign in to annotate this article.", "info")
        return redirect(url_for("auth.register", next=url_for("article_page", article_id=article.id)))

    selected_text = request.form.get("selected_text", "").strip()
    note = request.form.get("note", "").strip()
    annotation_type = request.form.get("annotation_type", "note").strip().lower()

    if annotation_type not in {"highlight", "underline", "note"}:
        message = "Invalid annotation type."
        if wants_json:
            return jsonify({"success": False, "message": message}), 400
        flash(message, "error")
        return redirect(url_for("article_page", article_id=article.id) + "#my-notes")

    if annotation_type in {"highlight", "underline"} and not selected_text:
        message = "Select a passage before saving this mark."
        if wants_json:
            return jsonify({"success": False, "message": message}), 400
        flash(message, "error")
        return redirect(url_for("article_page", article_id=article.id) + "#my-notes")

    if annotation_type == "note" and not note:
        message = "Please write your note before saving."
        if wants_json:
            return jsonify({"success": False, "message": message}), 400
        flash(message, "error")
        return redirect(url_for("article_page", article_id=article.id) + "#my-notes")

    if annotation_type in {"highlight", "underline"}:
        normalised_selected_text = re.sub(r"\s+", " ", selected_text).strip()
        existing_annotations = Annotation.query.filter_by(
            user_id=user_id,
            article_id=article.id
        ).all()

        for existing in existing_annotations:
            try:
                existing_data = json.loads(existing.content)
            except (ValueError, TypeError):
                continue
            if not isinstance(existing_data, dict):
                continue
            existing_text = re.sub(
                r"\s+", " ", existing_data.get("selected_text") or ""
            ).strip()
            if (
                existing_data.get("type") == annotation_type
                and existing_text == normalised_selected_text
            ):
                message = "This passage already has this mark."
                if wants_json:
                    return jsonify({"success": False, "duplicate": True, "message": message}), 409
                flash(message, "info")
                return redirect(url_for("article_page", article_id=article.id) + "#my-notes")

    annotation = Annotation(
        user_id=user_id,
        article_id=article.id,
        content=json.dumps({
            "type": annotation_type,
            "selected_text": selected_text,
            "note": note
        }, ensure_ascii=False)
    )
    db.session.add(annotation)
    db.session.commit()

    if wants_json:
        return jsonify({
            "success": True,
            "message": "Annotation saved.",
            "annotation": {
                "id": annotation.id,
                "type": annotation_type,
                "selected_text": selected_text,
                "note": note,
                "created_at": annotation.created_at.strftime("%d %b %Y") if annotation.created_at else ""
            }
        })

    flash("Your note has been saved.", "success")
    return redirect(url_for("article_page", article_id=article.id) + "#my-notes")


@app.route(
    "/article/<int:article_id>/annotations/<int:annotation_id>/delete",
    methods=["POST"]
)
def delete_article_annotation(article_id, annotation_id):
    wants_json = request.accept_mimetypes.best == "application/json"
    user_id = _require_login()

    if not user_id:
        if wants_json:
            return jsonify({"success": False, "message": "Please sign in again."}), 401
        return redirect(url_for("auth.register", next=url_for("article_page", article_id=article_id)))

    annotation = Annotation.query.filter_by(
        id=annotation_id,
        article_id=article_id,
        user_id=user_id
    ).first()

    if annotation is None:
        if wants_json:
            return jsonify({
                "success": False,
                "message": "This annotation was not found. It may already have been deleted."
            }), 404
        flash("This annotation could not be found.", "error")
        return redirect(url_for("article_page", article_id=article_id) + "#my-notes")

    db.session.delete(annotation)
    db.session.commit()

    if wants_json:
        return jsonify({"success": True, "annotation_id": annotation_id})

    flash("Annotation deleted.", "success")
    return redirect(url_for("article_page", article_id=article_id) + "#my-notes")


# --------------------------------------------------
# ARTICLE READER
# --------------------------------------------------

@app.route("/article/<int:article_id>")
def article_page(article_id):

    article = db.session.get(Article, article_id)

    if article is None:
        return render_template("404.html"), 404

    user_id = _require_login()

    annotations = []
    is_saved = False

    if user_id:

        annotations = (
            Annotation.query
            .filter_by(
                user_id=user_id,
                article_id=article.id
            )
            .order_by(Annotation.created_at.desc())
            .all()
        )

        is_saved = SavedArticle.query.filter_by(
            user_id=user_id,
            article_id=article.id
        ).first() is not None

        # Record the visit so the article appears in the user's history.
        try:
            visit = ArticleVisit.query.filter_by(
                user_id=user_id,
                article_id=article.id
            ).first()
            if visit:
                visit.visited_at = datetime.utcnow()
            else:
                db.session.add(
                    ArticleVisit(user_id=user_id, article_id=article.id)
                )
            db.session.commit()
        except Exception:
            db.session.rollback()
            app.logger.exception("Could not record article visit")

    annotation_items = []
    seen_article_marks = set()

    for annotation in annotations:

        try:
            item = json.loads(annotation.content)

            if not isinstance(item, dict):
                raise ValueError("Legacy annotation")

        except (
            ValueError,
            TypeError,
            json.JSONDecodeError
        ):

            item = {
                "type": "note",
                "selected_text": "",
                "note": annotation.content
            }

        # Older testing may have created duplicate marks.
        # Display one card per identical mark, without deleting database rows.
        if (
            item.get("type") in {"highlight", "underline"}
            and item.get("selected_text")
        ):
            normalised_text = re.sub(
                r"\s+",
                " ",
                item["selected_text"]
            ).strip()

            mark_key = (item["type"], normalised_text)

            if mark_key in seen_article_marks:
                continue

            seen_article_marks.add(mark_key)

        item.update({
            "id": annotation.id,
            "created_at": annotation.created_at
        })

        annotation_items.append(item)

    return render_template(
        "article.html",
        article=article,
        annotations=annotations,
        annotation_items=annotation_items,
        is_saved=is_saved,
        reading_time=_article_reading_time(article)
    )


# --------------------------------------------------
# GENERATE ARTICLE
# --------------------------------------------------

@app.route("/generate-article", methods=["POST"])
def generate_article_route():
    query = request.form.get("query", "").strip()
    topic_id_value = request.form.get("topic_id", "").strip()

    if not query:
        flash("Please enter a topic before generating an article.", "error")
        return redirect(url_for("explore"))

    topic_id = None
    database_topic = None

    if topic_id_value:
        try:
            topic_id = int(topic_id_value)
        except ValueError:
            flash("The selected topic is invalid.", "error")
            return redirect(url_for("explore"))

        database_topic = db.session.get(Topic, topic_id)

        if not database_topic:
            flash("That topic could not be found.", "error")
            return redirect(url_for("explore"))

        query = database_topic.title

    result = create_article(query, topic_id=topic_id)

    if not result.get("success"):
        error_text = result.get("error") or "We couldn't generate the article."
        research_errors = result.get("research_errors", [])

        app.logger.error("ARTICLE GENERATION FAILED: %s", error_text)
        app.logger.error("RESEARCH PROVIDER ERRORS: %s", research_errors)

        flash(error_text, "error")

        if topic_id and database_topic:
            return redirect(url_for("topic_page", slug=database_topic.slug))

        return redirect(url_for("search", q=query))

    article = result["article"]
    return redirect(url_for("article_page", article_id=article.id))

# --------------------------------------------------
# SAMPLE TOPIC PAGE
# --------------------------------------------------


@app.route("/topic/<slug>")
def topic_page(slug):

    # First check the original six topics.
    static_topic = find_topic(slug)

    # Then check topics discovered and stored in the database.
    database_topic = Topic.query.filter_by(slug=slug).first()

    # If this is an original static topic but its database record
    # does not exist, create the record using the existing model.
    if not database_topic and static_topic:

        try:
            database_topic = _get_or_create_database_topic(
                static_topic
            )
            db.session.commit()

        except Exception:
            db.session.rollback()
            app.logger.exception(
                "Could not create database topic: %s",
                slug
            )
            return render_template("404.html"), 404

    # A database topic is also a valid topic, even if it is not
    # included in the original static TOPICS list.
    if not database_topic:
        return render_template("404.html"), 404

    # Use the original static presentation data when available.
    # Otherwise, build the page data from the database record.
    if static_topic:
        topic = dict(static_topic)
        topic["source"] = (
            database_topic.source or "Rabbit Hole"
        )
    else:
        topic = _topic_dictionary(database_topic)

        # Find an article already associated with this topic.
    article = (
        db.session.query(Article)
        .filter_by(topic_id=database_topic.id)
        .order_by(Article.created_at.desc())
        .first()
    )

    # Check whether this article is already in the signed-in user's library.
    is_saved = False
    if user_id := _require_login():
        if article:
            is_saved = SavedArticle.query.filter_by(
                user_id=user_id,
                article_id=article.id
            ).first() is not None

    # Record visits for registered users.
    user_id = session.get("user_id")

    if user_id:

        visit = TopicVisit.query.filter_by(
            user_id=user_id,
            topic_id=database_topic.id
        ).first()

        if visit:
            visit.visited_at = datetime.utcnow()
        else:
            db.session.add(
                TopicVisit(
                    user_id=user_id,
                    topic_id=database_topic.id
                )
            )

        db.session.commit()

    connected_topics = []

    # Use saved topic connections where they exist.
    connections = (
        TopicConnection.query
        .filter_by(topic_id=database_topic.id)
        .all()
    )

    for connection in connections:

        related = connection.connected_topic

        if not related:
            continue

        connected_topics.append({
            "title": related.title,
            "category": related.category,
            "slug": related.slug,
            "summary": related.summary
        })

    # Retain curated connections for the original topics.
    # Deduplicate links because several concept names can map to
    # the same existing topic page.
    if static_topic and not connected_topics:

        seen_related_slugs = set()

        for connection_name in static_topic.get("connections", []):

            related_slug = EXTRA_TOPICS.get(connection_name)

            related_static = (
                find_topic(related_slug)
                if related_slug
                else next(
                    (
                        item for item in TOPICS
                        if item["title"].casefold()
                        == connection_name.casefold()
                    ),
                    None
                )
            )

            if not related_static:
                continue

            if related_static["slug"] in seen_related_slugs:
                continue

            related_database = Topic.query.filter_by(
                slug=related_static["slug"]
            ).first()

            if not related_database:
                continue

            seen_related_slugs.add(related_static["slug"])

            connected_topics.append({
                "title": related_database.title,
                "category": related_database.category,
                "slug": related_database.slug,
                "summary": related_database.summary
            })


    return render_template(
        "topic.html",
        topic=topic,
        database_topic=database_topic,
        connected_topics=connected_topics,
        article=article,
        is_saved=is_saved
    )

# --------------------------------------------------
# CONTINUE AS GUEST
# --------------------------------------------------

@app.route("/continue-as-guest")
def continue_as_guest():

    session["guest_mode"] = True

    return redirect(url_for("home"))

# --------------------------------------------------
# LOGOUT
# --------------------------------------------------
@app.route("/logout")
def logout():

    if session.get("user_id"):
        # Registered account: end the signed-in session.
        session.clear()
    else:
        # Guest: end guest mode without deleting local browser data.
        session.pop("guest_mode", None)

    return redirect(url_for("home"))

@app.route("/explore")
def explore():

    # Start with the six original topics.
    all_topics = list(TOPICS)

    # Add topics already discovered and saved in the database.
    database_topics = (
        Topic.query
        .order_by(Topic.created_at.desc())
        .all()
    )

    existing_slugs = {
        topic["slug"] for topic in all_topics
    }

    for database_topic in database_topics:

        if database_topic.slug not in existing_slugs:

            all_topics.append(
                _topic_dictionary(database_topic)
            )

            existing_slugs.add(database_topic.slug)

    # Group topics by category.
    categories = {}

    for topic in all_topics:

        category = topic.get("category", "Other")

        categories.setdefault(category, []).append(topic)

    return render_template(
        "explore.html",
        categories=categories,
        featured_topics=all_topics,
        total_topics=len(all_topics)
    )

@app.route("/api/discover-topics")
def discover_topics():

    # Each click can search a different subject area within the
    # selected category. This avoids repeatedly querying one
    # identical phrase and returning the same first six topics.
    category_queries = {
        "Technology": [
            "computer science concepts and inventions",
            "engineering innovations and technologies",
            "emerging technologies and computing",
            "inventions that changed the world",
            "robotics automation and information technology",
        ],
        "Science": [
            "astronomy phenomena and discoveries",
            "physics concepts and experiments",
            "biology discoveries and natural phenomena",
            "earth science and geological processes",
            "mathematical concepts and discoveries",
        ],
        "History": [
            "ancient civilizations and archaeological discoveries",
            "historical events that changed the world",
            "forgotten historical figures and places",
            "history of inventions and exploration",
            "historical mysteries and discoveries",
        ],
        "Culture": [
            "world art movements and cultural traditions",
            "archaeology and ancient art",
            "languages and cultural history",
            "music history and cultural movements",
            "world heritage and cultural practices",
        ],
        "Geography": [
            "natural wonders and unusual landscapes",
            "geographical phenomena and landforms",
            "oceans rivers and extreme environments",
            "islands and remote geographical places",
            "climate and earth systems",
        ],
    }

    category = request.args.get("category", "").strip()

    if category not in category_queries:
        category = "Science"

    queries = category_queries[category][:]
    random.shuffle(queries)

    discovered = []
    seen_slugs = {
        item["slug"] for item in TOPICS
    }

    try:
        for search_query in queries:

            if len(discovered) >= 6:
                break

            results = search_wikipedia(search_query, limit=20)

            for result in results:

                title = (result.get("title") or "").strip()

                if not title:
                    continue

                slug = _topic_slug(title)

                # Skip empty slugs, original topics, previously
                # discovered topics, and duplicates in this response.
                if not slug or slug in seen_slugs:
                    continue

                existing = Topic.query.filter_by(slug=slug).first()

                if existing:
                    seen_slugs.add(slug)
                    continue

                summary = re.sub(
                    r"<[^>]*>",
                    "",
                    result.get("summary") or ""
                ).strip()

                if not summary:
                    summary = (
                        f"Discover the ideas and research behind {title}."
                    )

                topic = Topic(
                    slug=slug,
                    title=title[:200],
                    category=category,
                    summary=summary,
                    description=summary,
                    source="Wikipedia"
                )

                db.session.add(topic)
                db.session.flush()

                seen_slugs.add(slug)

                discovered.append({
                    "title": topic.title,
                    "slug": topic.slug,
                    "category": topic.category,
                    "summary": topic.summary,
                    "description": topic.description,
                    "read_time": 5,
                    "connections": 0
                })

                if len(discovered) >= 6:
                    break

        db.session.commit()

    except Exception:
        db.session.rollback()

        app.logger.exception("Topic discovery failed")

        return jsonify({
            "success": False,
            "topics": [],
            "message": (
                "New discoveries are temporarily unavailable. "
                "Please try again."
            )
        }), 500

    return jsonify({
        "success": True,
        "topics": discovered,
        "message": (
            "New topics discovered."
            if discovered
            else "No new topics were found. Try another category."
        )
    })


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    # Debug mode only when explicitly enabled in .env (never on Render,
    # which starts the app with gunicorn and does not run this block).
    app.run(
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
        port=5001
    )