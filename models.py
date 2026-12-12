from extensions import db
from datetime import datetime

# --------------------------------------------------
# USER
# --------------------------------------------------

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=True
    )
    
    role = db.Column(
    db.String(20),
    nullable=False,
    default="member",
    server_default="member"
    )

    # Existing accounts remain verified when this column is added.
    # New email/password registrations explicitly set this to False.
    is_verified = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        server_default=db.true()
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )


# --------------------------------------------------
# TOPIC
# --------------------------------------------------

class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)

    slug = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    category = db.Column(
        db.String(100),
        nullable=False
    )

    summary = db.Column(
        db.Text,
        nullable=False
    )

    description = db.Column(db.Text)

    source = db.Column(db.String(200))

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )


# --------------------------------------------------
# ARTICLE
# --------------------------------------------------

class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(250),
        nullable=False
    )

    # Original topic or search query submitted by the user
    query = db.Column(
        db.String(500),
        nullable=True,
        index=True
    )

    summary = db.Column(db.Text)

    content = db.Column(db.Text)

    source = db.Column(db.String(200))

    source_url = db.Column(
        db.String(1000),
        unique=True
    )

    topic_id = db.Column(
        db.Integer,
        db.ForeignKey("topics.id"),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    topic = db.relationship(
        "Topic",
        backref=db.backref("articles", lazy=True)
    )


# --------------------------------------------------
# SAVED ARTICLES
# --------------------------------------------------

class SavedArticle(db.Model):
    __tablename__ = "saved_articles"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    article_id = db.Column(
        db.Integer,
        db.ForeignKey("articles.id"),
        nullable=False
    )

    saved_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "article_id",
            name="unique_user_saved_article"
        ),
    )

    user = db.relationship(
        "User",
        backref=db.backref("saved_articles", lazy=True)
    )

    article = db.relationship(
        "Article",
        backref=db.backref("saved_by_users", lazy=True)
    )


# --------------------------------------------------
# ANNOTATIONS
# --------------------------------------------------

class Annotation(db.Model):
    __tablename__ = "annotations"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    article_id = db.Column(
        db.Integer,
        db.ForeignKey("articles.id"),
        nullable=False
    )

    # Stores highlights, underlines and personal notes
    content = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    user = db.relationship(
        "User",
        backref=db.backref("annotations", lazy=True)
    )

    article = db.relationship(
        "Article",
        backref=db.backref("annotations", lazy=True)
    )


# --------------------------------------------------
# JOURNEYS
# --------------------------------------------------

class Journey(db.Model):
    __tablename__ = "journeys"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    user = db.relationship(
        "User",
        backref=db.backref("journeys", lazy=True)
    )


# --------------------------------------------------
# JOURNEY STEPS
# A step can contain either a topic or an article.
# --------------------------------------------------

class JourneyStep(db.Model):
    __tablename__ = "journey_steps"

    id = db.Column(db.Integer, primary_key=True)

    journey_id = db.Column(
        db.Integer,
        db.ForeignKey("journeys.id"),
        nullable=False
    )

    topic_id = db.Column(
        db.Integer,
        db.ForeignKey("topics.id"),
        nullable=True
    )

    article_id = db.Column(
        db.Integer,
        db.ForeignKey("articles.id"),
        nullable=True
    )

    position = db.Column(
        db.Integer,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    journey = db.relationship(
        "Journey",
        backref=db.backref(
            "steps",
            lazy=True,
            order_by="JourneyStep.position"
        )
    )

    topic = db.relationship("Topic")

    article = db.relationship("Article")

    __table_args__ = (
        db.UniqueConstraint(
            "journey_id",
            "position",
            name="unique_journey_step_position"
        ),
        db.CheckConstraint(
            "(topic_id IS NOT NULL AND article_id IS NULL) OR "
            "(topic_id IS NULL AND article_id IS NOT NULL)",
            name="journey_step_has_one_destination"
        ),
    )


# --------------------------------------------------
# TOPIC CONNECTIONS
# --------------------------------------------------

class TopicConnection(db.Model):
    __tablename__ = "topic_connections"

    id = db.Column(db.Integer, primary_key=True)

    topic_id = db.Column(
        db.Integer,
        db.ForeignKey("topics.id"),
        nullable=False
    )

    connected_topic_id = db.Column(
        db.Integer,
        db.ForeignKey("topics.id"),
        nullable=False
    )

    relationship_type = db.Column(
        db.String(100),
        default="related",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    topic = db.relationship(
        "Topic",
        foreign_keys=[topic_id]
    )

    connected_topic = db.relationship(
        "Topic",
        foreign_keys=[connected_topic_id]
    )

    __table_args__ = (
        db.UniqueConstraint(
            "topic_id",
            "connected_topic_id",
            name="unique_topic_connection"
        ),
        db.CheckConstraint(
            "topic_id != connected_topic_id",
            name="different_topics"
        ),
    )


# --------------------------------------------------
# SEARCH HISTORY
# --------------------------------------------------

class SearchHistory(db.Model):
    __tablename__ = "search_history"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    query = db.Column(
        db.String(300),
        nullable=False
    )

    searched_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    user = db.relationship(
        "User",
        backref=db.backref("search_history", lazy=True)
    )


# --------------------------------------------------
# TOPIC VISITS
# --------------------------------------------------

class TopicVisit(db.Model):
    __tablename__ = "topic_visits"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    topic_id = db.Column(
        db.Integer,
        db.ForeignKey("topics.id"),
        nullable=False
    )

    visited_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    user = db.relationship(
        "User",
        backref=db.backref("topic_visits", lazy=True)
    )

    topic = db.relationship(
        "Topic",
        backref=db.backref("visits", lazy=True)
    )


# --------------------------------------------------
# ARTICLE VISITS
# Records articles a signed-in user opened (for example from search
# results), so they appear in the exploration history.
# --------------------------------------------------

class ArticleVisit(db.Model):
    __tablename__ = "article_visits"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    article_id = db.Column(
        db.Integer,
        db.ForeignKey("articles.id"),
        nullable=False
    )

    visited_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "article_id",
            name="unique_user_article_visit"
        ),
    )

    user = db.relationship(
        "User",
        backref=db.backref("article_visits", lazy=True)
    )

    article = db.relationship(
        "Article",
        backref=db.backref("visits", lazy=True)
    )


# --------------------------------------------------
# RESEARCH SOURCES
# --------------------------------------------------

class ResearchSource(db.Model):
    __tablename__ = "research_sources"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(500),
        nullable=False
    )

    url = db.Column(
        db.String(1500),
        nullable=False,
        unique=True
    )

    provider = db.Column(
        db.String(100),
        nullable=False
    )

    doi = db.Column(db.String(255))

    abstract_or_snippet = db.Column(db.Text)

    publication_year = db.Column(db.Integer)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )


# --------------------------------------------------
# ARTICLE SOURCES
# Connects articles to their actual research references.
# --------------------------------------------------

class ArticleSource(db.Model):
    __tablename__ = "article_sources"

    article_id = db.Column(
        db.Integer,
        db.ForeignKey("articles.id"),
        primary_key=True
    )

    source_id = db.Column(
        db.Integer,
        db.ForeignKey("research_sources.id"),
        primary_key=True
    )

    citation_label = db.Column(
        db.String(10),
        nullable=False
    )

    article = db.relationship(
        "Article",
        backref=db.backref(
            "research_sources",
            lazy=True
        )
    )

    source = db.relationship(
        "ResearchSource",
        backref=db.backref(
            "article_references",
            lazy=True
        )
    )
