
import os
import ssl
import json
import re
import certifi
import urllib.request
import urllib.error
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeoutError

from dotenv import load_dotenv

load_dotenv()


def clean_research_excerpt(text):
    """
    Clean research excerpts before displaying them.

    Removes Arabic/Urdu-script text from English-language excerpts
    and removes repeated PDF page-number sequences.
    """

    if not text:
        return ""

    text = str(text).strip()

    # Detect Arabic-script characters commonly used in Urdu.
    arabic_script_count = sum(
        1 for char in text
        if (
            "\u0600" <= char <= "\u06FF"
            or "\u0750" <= char <= "\u077F"
            or "\u08A0" <= char <= "\u08FF"
        )
    )

    # If an excerpt contains substantial Arabic-script text,
    # do not display it as an English research excerpt.
    if arabic_script_count >= 5:
        return ""

    # Remove page references such as:
    # 175 of 408
    # -- 176 of 408 --
    # 177 of 408 ---
    text = re.sub(
        r"[-–—\s]*\b\d{1,4}\s+of\s+\d{1,5}\b[-–—\s]*",
        " ",
        text,
        flags=re.IGNORECASE
    )

    # Remove repeated standalone page numbers separated by dashes.
    text = re.sub(
        r"(?:\s*[-–—]\s*\d{1,4}\s*){2,}",
        " ",
        text
    )

    # Remove repeated separators and excessive whitespace.
    text = re.sub(r"[-–—]{2,}", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip(" -–—|")

    # If the remaining excerpt is mostly numbers or punctuation,
    # it is not useful as a readable description.
    meaningful_characters = re.sub(
        r"[\W\d_]",
        "",
        text,
        flags=re.UNICODE
    )

    if len(meaningful_characters) < 20:
        return ""

    return text


def search_web(query, max_results=5):
    """
    Search the web using Tavily and return relevant results.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from the environment.")

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    url = "https://api.tavily.com/search"

    payload = {
        "api_key": api_key,
        "query": query.strip(),
        "max_results": max_results,
        "search_depth": "basic"
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    context = ssl.create_default_context(cafile=certifi.where())

    try:
        with urllib.request.urlopen(
            request,
            context=context,
            timeout=8
        ) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = []

        for item in data.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": clean_research_excerpt(
                    item.get("content", "")
                ),
                "source": "Tavily",
                "score": item.get("score", 0)
            })

        return results

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Tavily API returned HTTP {error.code}."
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Tavily: {error.reason}"
        ) from error


def reconstruct_abstract(inverted_index):
    """
    Convert OpenAlex's inverted abstract index into readable text.
    """

    if not inverted_index:
        return ""

    words = []

    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))

    words.sort(key=lambda item: item[0])

    return " ".join(word for position, word in words)


def search_openalex(query, max_results=5):
    """
    Search academic publications using the OpenAlex API.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    params = urllib.parse.urlencode({
        "search": query.strip(),
        "per-page": max_results
    })

    url = f"https://api.openalex.org/works?{params}"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "RabbitHole/1.0"}
    )

    context = ssl.create_default_context(cafile=certifi.where())

    try:
        with urllib.request.urlopen(
            request,
            context=context,
            timeout=8
        ) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = []

        for item in data.get("results", []):
            abstract = reconstruct_abstract(
                item.get("abstract_inverted_index")
            )

            results.append({
                "title": item.get("title") or "",
                "url": item.get("doi") or item.get("id") or "",
                "content": clean_research_excerpt(abstract),
                "source": "OpenAlex",
                "score": None,
                "publication_year": item.get("publication_year"),
                "doi": item.get("doi")
            })

        return results

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"OpenAlex API returned HTTP {error.code}."
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to OpenAlex: {error.reason}"
        ) from error


def search_crossref(query, max_results=5):
    """
    Search scholarly publications using the Crossref API.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    params = urllib.parse.urlencode({
        "query": query.strip(),
        "rows": max_results
    })

    url = f"https://api.crossref.org/works?{params}"

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "RabbitHole/1.0"
        }
    )

    context = ssl.create_default_context(cafile=certifi.where())

    try:
        with urllib.request.urlopen(
            request,
            context=context,
            timeout=8
        ) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = []

        for item in data.get("message", {}).get("items", []):
            title_list = item.get("title") or []
            title = title_list[0] if title_list else ""

            doi = item.get("DOI", "")

            results.append({
                "title": title,
                "url": f"https://doi.org/{doi}" if doi else "",
                "content": "",
                "source": "Crossref",
                "score": None,
                "publication_year": (
                    item.get("published", {})
                    .get("date-parts", [[None]])[0][0]
                ),
                "doi": doi,
                "publisher": item.get("publisher", ""),
                "authors": [
                    author.get("given", "") + " " + author.get("family", "")
                    for author in item.get("author", [])
                ]
            })

        return results

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Crossref API returned HTTP {error.code}."
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Crossref: {error.reason}"
        ) from error


def search_all_sources(query, max_results=5):
    """Search providers concurrently with a bounded wait.

    A slow or unavailable provider must not hold up results from the
    providers that have already responded. Each network request also has
    its own short socket timeout.
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    providers = [
        ("Tavily", search_web),
        ("OpenAlex", search_openalex),
        ("Crossref", search_crossref),
    ]
    all_results = []
    errors = {}
    executor = ThreadPoolExecutor(max_workers=len(providers))
    future_to_name = {
        executor.submit(fn, query, max_results): name
        for name, fn in providers
    }

    try:
        for future in as_completed(future_to_name, timeout=9):
            name = future_to_name[future]
            try:
                all_results.extend(future.result())
            except Exception as error:
                errors[name] = str(error)
                print(f"{name} search failed: {error}")
    except FuturesTimeoutError:
        for future, name in future_to_name.items():
            if not future.done():
                future.cancel()
                errors[name] = "Provider timed out; continuing with available results."
    finally:
        # Do not wait for a slow provider after the bounded search window.
        executor.shutdown(wait=False, cancel_futures=True)

    # Put evidence-bearing results first. Metadata-only records remain
    # available for references, but should not crowd out useful evidence.
    all_results.sort(
        key=lambda item: bool((item.get("content") or "").strip()),
        reverse=True
    )

    unique_results = []
    seen_identifiers = set()
    for item in all_results:
        doi = (item.get("doi") or "").strip().lower()
        doi = doi.replace("https://doi.org/", "").replace("http://doi.org/", "")
        doi = doi.replace("https://dx.doi.org/", "").replace("http://dx.doi.org/", "")
        doi = doi.replace("doi:", "")
        url = (item.get("url") or "").strip().lower().rstrip("/")
        title = " ".join((item.get("title") or "").lower().split())
        identifier = f"doi:{doi}" if doi else (f"url:{url}" if url else f"title:{title}")
        if identifier not in seen_identifiers:
            seen_identifiers.add(identifier)
            unique_results.append(item)

    return {
        "query": query.strip(),
        "total_results": len(unique_results),
        "results": unique_results,
        "errors": errors,
    }

