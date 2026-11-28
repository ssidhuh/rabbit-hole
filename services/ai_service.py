
import os
import json
import ssl
import re
import certifi
import urllib.request
import urllib.error
from pathlib import Path
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Primary AI provider: Groq
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-20b"

# Fallback AI provider: OpenRouter free-model router
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "openrouter/free"


# Keep research evidence useful without sending unnecessarily large prompts.
MAX_ARTICLE_SOURCES = 6
MAX_SOURCE_CHARS = 2600
MAX_REVIEW_SOURCES = 5
MAX_REVIEW_SOURCE_CHARS = 1500


def clean_article_title(article):
    """Remove Markdown formatting from the first heading only."""
    lines = article.splitlines()

    for index, line in enumerate(lines):
        if line.strip():
            cleaned = line.strip()
            cleaned = re.sub(r"^#{1,6}\s*", "", cleaned)
            cleaned = cleaned.strip("*_ ").strip()
            lines[index] = cleaned
            break

    return "\n".join(lines)


def _error_message(error, provider="AI service"):
    """Return a readable API error without exposing credentials."""
    try:
        details = json.loads(error.read().decode("utf-8"))
        message = details.get("error", {}).get("message", "")
    except Exception:
        message = ""

    if error.code == 429:
        return (
            f"{provider} has reached its usage or rate limit. "
            "Please try again later."
        )

    if message:
        return f"{provider} API error ({error.code}): {message}"

    return f"{provider} returned HTTP {error.code}."


def _send_chat_request(
    api_url,
    api_key,
    model,
    messages,
    max_tokens,
    provider,
    timeout=18
):
    """Send a chat-completion request to an OpenAI-compatible provider."""

    if not api_key:
        raise ValueError(f"{provider} API key not found in .env.")

    payload = {
        "model": model,
        "messages": messages
    }

    if provider == "Groq":
        payload["max_completion_tokens"] = max_tokens
    else:
        payload["max_tokens"] = max_tokens

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "RabbitHole/1.0",
        "Accept": "application/json"
    }

    if provider == "OpenRouter":
        headers["X-Title"] = "Rabbit Hole"

    request = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    context = ssl.create_default_context(cafile=certifi.where())

    with urllib.request.urlopen(
        request,
        context=context,
        timeout=timeout
    ) as response:
        result = json.loads(response.read().decode("utf-8"))

    content = result["choices"][0]["message"]["content"]

    if not content or not content.strip():
        raise ValueError(f"{provider} returned an empty response.")

    return content.strip(), result.get("model", model)


def _call_groq(messages, max_tokens, timeout=18):
    """Send a request to Groq."""
    return _send_chat_request(
        api_url=GROQ_API_URL,
        api_key=os.getenv("GROQ_API_KEY"),
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        provider="Groq",
        timeout=timeout
    )


def _call_openrouter(messages, max_tokens, timeout=18):
    """Send a request to OpenRouter's free-model router."""
    return _send_chat_request(
        api_url=OPENROUTER_API_URL,
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model=OPENROUTER_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        provider="OpenRouter",
        timeout=timeout
    )


def _call_ai(messages, max_tokens, timeout=18):
    """Use Groq first and fall back once when it is rate-limited/unreachable."""
    try:
        content, model = _call_groq(messages, max_tokens, timeout)
        return content, f"Groq ({model})"
    except urllib.error.HTTPError as groq_error:
        # A quota/rate-limit response is the expected fallback condition.
        if groq_error.code not in (429, 503, 504):
            raise
        groq_reason = _error_message(groq_error, "Groq")
    except (urllib.error.URLError, TimeoutError) as groq_error:
        groq_reason = f"Groq connection failed: {groq_error}"

    print(f"{groq_reason} Trying OpenRouter once...")
    try:
        content, model = _call_openrouter(messages, max_tokens, timeout)
        print(f"OpenRouter fallback succeeded: {model}")
        return content, f"OpenRouter ({model})"
    except Exception as fallback_error:
        if isinstance(fallback_error, urllib.error.HTTPError):
            fallback_reason = _error_message(fallback_error, "OpenRouter")
        else:
            fallback_reason = str(fallback_error)
        raise RuntimeError(
            f"Groq unavailable ({groq_reason}); OpenRouter fallback failed ({fallback_reason})."
        ) from fallback_error


def _prepare_article_sources(research_results):
    """
    Prepare relevant evidence while preserving original source IDs.
    Empty-content records remain available for the reference list,
    but are never treated as factual evidence.
    """
    sources = []

    for index, source in enumerate(research_results, start=1):
        content = (source.get("content") or "").strip()

        if not content:
            continue

        sources.append({
            "id": f"S{index}",
            "title": source.get("title") or "Untitled source",
            "url": source.get("url") or "",
            "provider": source.get("source") or "Unknown",
            "content": content[:MAX_SOURCE_CHARS]
        })

        if len(sources) >= MAX_ARTICLE_SOURCES:
            break

    return sources


def validate_citations(article, research_results):
    """Check whether citations refer to usable research sources."""
    all_source_ids = set()
    usable_source_ids = set()

    for index, source in enumerate(research_results, start=1):
        source_id = f"S{index}"
        all_source_ids.add(source_id)

        content = source.get("content", "")

        if content and content.strip():
            usable_source_ids.add(source_id)

    cited_source_ids = {
        f"S{source_id}"
        for source_id in re.findall(r"\[S(\d+)\]", article)
    }

    unknown_citations = sorted(cited_source_ids - all_source_ids)

    metadata_only_citations = sorted(
        cited_source_ids & (all_source_ids - usable_source_ids)
    )

    uncited_sources = sorted(usable_source_ids - cited_source_ids)

    return {
        "valid": (
            len(unknown_citations) == 0
            and len(metadata_only_citations) == 0
        ),
        "cited_sources": sorted(cited_source_ids),
        "unknown_citations": unknown_citations,
        "metadata_only_citations": metadata_only_citations,
        "uncited_sources": uncited_sources
    }


def verify_article_claims(article, research_results):
    """
    Review cited factual claims against their actual source content.
    This is an AI-assisted review, not definitive verification.
    """
    cited_ids = {
        f"S{source_id}"
        for source_id in re.findall(r"\[S(\d+)\]", article)
    }

    usable_sources = []

    for index, source in enumerate(research_results, start=1):
        source_id = f"S{index}"
        content = (source.get("content") or "").strip()

        if source_id not in cited_ids or not content:
            continue

        usable_sources.append({
            "id": source_id,
            "title": source.get("title") or "Untitled",
            "content": content[:MAX_REVIEW_SOURCE_CHARS]
        })

        if len(usable_sources) >= MAX_REVIEW_SOURCES:
            break

    if not usable_sources:
        return {
            "success": False,
            "reviews": [],
            "error": "No cited sources with usable evidence were available."
        }

    system_prompt = """
You are an evidence reviewer for Rabbit Hole.

Compare factual claims in the article with the actual supplied
research excerpts.

Review only factual claims that contain citations.

For each reviewed claim:
- Identify its citation IDs.
- Examine the corresponding source content.
- Decide whether the evidence supports the claim.

Use only these statuses:
supported
partially_supported
not_supported
insufficient_evidence

Never use outside knowledge.
Never assume a claim is true because it sounds plausible.
Titles and URLs are not evidence.
Do not invent facts or references.
Explain each decision briefly.

Return valid JSON only, using this structure:

{
  "reviews": [
    {
      "claim": "The factual claim.",
      "cited_sources": ["S1"],
      "status": "supported",
      "explanation": "Brief explanation."
    }
  ]
}
"""

    user_prompt = (
        "ARTICLE:\n"
        + article
        + "\n\nRESEARCH EVIDENCE:\n"
        + json.dumps(
            usable_sources,
            ensure_ascii=False,
            separators=(",", ":")
        )
        + "\n\nReview the cited factual claims."
    )

    try:
        review_text, _ = _call_ai(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1200
        )

        review_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            review_text.strip()
        )

        review_data = json.loads(review_text)

        return {
            "success": True,
            "reviews": review_data.get("reviews", []),
            "error": None
        }

    except Exception as error:
        return {
            "success": False,
            "reviews": [],
            "error": str(error)
        }


def generate_article(query, research_results, max_tokens=2500):
    """
    Generate a detailed educational article grounded in research.
    """
    if not query or not query.strip():
        return {
            "success": False,
            "content": None,
            "error": "A search topic is required."
        }

    if not research_results:
        return {
            "success": False,
            "content": None,
            "error": "No research results were provided."
        }

    sources = _prepare_article_sources(research_results)

    if not sources:
        return {
            "success": False,
            "content": None,
            "error": "No research sources contained usable evidence."
        }

    system_prompt = """
You are the research writer for Rabbit Hole, a knowledge-discovery
and educational reading platform.

Create a substantial, coherent and engaging educational article.
The reader should finish with a genuine understanding of the subject
and an appreciation of its important connections.

ARTICLE QUALITY:

- Write like a high-quality educational publication, not a search
  result summary.
- Begin with the foundations and build toward more advanced ideas.
- Explain technical terms when they first appear.
- Explain why important concepts matter.
- Use meaningful sections and well-developed paragraphs.
- Include relevant examples, applications and context.
- Adapt depth and structure to the subject.
- For specialised subjects, retain the necessary technical detail
  while explaining it clearly.
- Avoid repetition, filler and generic statements.
- Do not force unrelated sections into the article.
- Do not shorten an article merely to make it concise.
- Use the available output space to explain the subject properly.

RESEARCH AND ACCURACY:

1. Use supplied research content as the factual basis.
2. Do not invent facts, statistics, studies or references.
3. Do not claim that a source supports something unless its content
   actually provides that information.
4. Sources with empty content provide bibliographic information only.
   Never use them as factual evidence.
5. Cite factual claims using source IDs such as [S1].
6. Place citations close to the relevant claims.
7. Never invent source IDs.
8. Acknowledge limitations when the available evidence is incomplete.
9. Do not make unsupported claims simply to make the article longer.

MATHEMATICS AND TECHNICAL CONTENT:

- Use standard LaTeX delimiters:
  inline: \\( ... \\)
  display: \\[ ... \\]
- Use mathematically correct notation.
- Explain every important equation in ordinary language.
- Define symbols immediately after introducing an equation.
- Include equations only when they genuinely help explain the topic.
- If an expression cannot be explained clearly, describe the concept
  in words instead.
- Never place mathematical expressions inside code blocks.

TABLES:

- Use tables only when they make comparisons genuinely easier.
- Keep column headings and cells concise.
- Do not force ordinary explanations into tables.
- Prefer paragraphs or bullet points when they communicate better.

FORMATTING:

- Return clean Markdown.
- Start with exactly one descriptive heading: # Article title
- Do not put bold markers around the title.
- Use ## for main sections and ### for subsections.
- Use lists when they improve readability.
- Do not include a separate bibliography.
- Do not output raw HTML.
- Do not add a fictional author or publication date.

Rabbit Hole displays the research references separately.
Citation markers such as [S1] will become clickable references.
"""

    user_prompt = f"""
Write a detailed, research-based educational article about:

{query}

Use the supplied research material carefully. Build a clear explanation
from foundational ideas to the most relevant advanced concepts.

RESEARCH MATERIAL:

{json.dumps(sources, ensure_ascii=False, separators=(",", ":"))}
"""

    try:
        article, model_used = _call_ai(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=max_tokens
        )

        article = clean_article_title(article)

        citation_validation = validate_citations(
            article,
            research_results
        )

        return {
            "success": True,
            "content": article,
            "model": model_used,
            "citation_validation": citation_validation,
            "error": None
        }

    except urllib.error.HTTPError as error:
        return {
            "success": False,
            "content": None,
            "error": _error_message(error)
        }

    except urllib.error.URLError as error:
        return {
            "success": False,
            "content": None,
            "error": f"Connection error: {error.reason}"
        }

    except Exception as error:
        return {
            "success": False,
            "content": None,
            "error": str(error)
        }


def generate_researched_article(query, research_results, max_tokens=2500):
    """Generate once on the user-facing path; evidence review is optional/offline."""
    result = generate_article(query, research_results, max_tokens)
    if not result.get("success"):
        return result

    return {
        "success": True,
        "query": query,
        "content": result["content"],
        "model": result.get("model"),
        "citation_validation": result.get("citation_validation"),
        "evidence_review": None,
        "verification_completed": False,
        "error": None,
    }
