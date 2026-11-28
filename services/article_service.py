
from models import Article, ResearchSource, ArticleSource
from extensions import db

from services.research_service import search_all_sources
from services.ai_service import generate_researched_article
import threading


_generation_locks = {}
_generation_locks_guard = threading.Lock()

def _lock_for_query(query):
    key = " ".join(query.casefold().split())
    with _generation_locks_guard:
        return _generation_locks.setdefault(key, threading.Lock())


def find_existing_article(query):
    """Find an article previously generated from the same query."""
    return (
        db.session.query(Article)
        .filter(
            db.func.lower(Article.query) == query.strip().lower()
        )
        .first()
    )


def save_research_sources(article, research_results):
    """Save research sources and connect them to the article."""
    saved_sources = []

    for index, result in enumerate(research_results, start=1):
        url = (result.get("url") or "").strip()

        if not url:
            continue

        source = ResearchSource.query.filter_by(url=url).first()

        if not source:
            source = ResearchSource(
                title=result.get("title") or "Untitled source",
                url=url,
                provider=result.get("source") or "Unknown",
                doi=result.get("doi"),
                abstract_or_snippet=result.get("content") or None,
                publication_year=result.get("publication_year")
            )

            db.session.add(source)
            db.session.flush()

        existing_link = ArticleSource.query.filter_by(
            article_id=article.id,
            source_id=source.id
        ).first()

        if not existing_link:
            db.session.add(
                ArticleSource(
                    article_id=article.id,
                    source_id=source.id,
                    citation_label=f"S{index}"
                )
            )

        saved_sources.append(source)

    return saved_sources


def _create_article_locked(query, topic_id=None):
    """
    Retrieve research, generate an educational article,
    and save its content and references in PostgreSQL.
    """
    if not query or not query.strip():
        return {
            "success": False,
            "error": "Please enter a topic."
        }

    query = query.strip()

    try:
        # 1. Reuse an existing article when available.
        existing_article = find_existing_article(query)

        if existing_article:
            if topic_id and not existing_article.topic_id:
                existing_article.topic_id = topic_id
                db.session.commit()

            return {
                "success": True,
                "cached": True,
                "article": existing_article,
                "error": None
            }

        # 2. Collect research from all available providers.
        research_data = search_all_sources(query)
        research_results = research_data.get("results", [])

        if not research_results:
            return {
                "success": False,
                "error": (
                    "No research sources could be retrieved. "
                    "Please try again shortly."
                ),
                "research_errors": research_data.get("errors", [])
            }

        # 3. Generate the article and review its evidence.
        ai_result = generate_researched_article(
            query,
            research_results
        )

        if not ai_result.get("success"):
            return {
                "success": False,
                "error": ai_result.get(
                    "error",
                    "The article could not be generated."
                ),
                "research_errors": research_data.get("errors", [])
            }

        content = ai_result.get("content")

        if not content or not content.strip():
            return {
                "success": False,
                "error": "The AI returned an empty article."
            }

        # 4. Extract a clean title from the first heading.
        title = next(
            (
                line.strip().lstrip("#").strip("*_ ").strip()
                for line in content.splitlines()
                if line.strip()
            ),
            query
        )

        # 5. Create the article.
        article = Article(
            title=title[:250],
            query=query,
            content=content,
            topic_id=topic_id
        )

        db.session.add(article)
        db.session.flush()

        # 6. Save the article's research references.
        save_research_sources(article, research_results)

        # 7. Commit article and references together.
        db.session.commit()

        return {
            "success": True,
            "cached": False,
            "article": article,
            "citation_validation": ai_result.get(
                "citation_validation"
            ),
            "evidence_review": ai_result.get("evidence_review"),
            "verification_completed": ai_result.get(
                "verification_completed",
                False
            ),
            "research_errors": research_data.get("errors", []),
            "error": None
        }

    except Exception as error:
        db.session.rollback()

        return {
            "success": False,
            "error": str(error)
        }


def create_article(query, topic_id=None):
    """Reuse cached articles and serialize concurrent generation per query."""
    if not query or not query.strip():
        return {"success": False, "error": "Please enter a topic."}

    query = query.strip()
    lock = _lock_for_query(query)
    # Waiting requests reuse the article created by the first request.
    with lock:
        existing = find_existing_article(query)
        if existing:
            if topic_id and not existing.topic_id:
                existing.topic_id = topic_id
                db.session.commit()
            return {
                "success": True,
                "cached": True,
                "article": existing,
                "error": None,
            }
        return _create_article_locked(query, topic_id=topic_id)
