"""Web research tools boilerplate for ADK agents."""

from __future__ import annotations

import os
import httpx
from typing import Any

from ..beforeCallBack import register

httpsClient = httpx.AsyncClient(timeout=20.0)


async def callTavily(query: str) -> dict[str, Any]:
    """Search the web with Tavily for current information.

    Use this for recent news, general web results, or when you need
    up-to-date sources beyond academic papers or knowledge graphs.

    Args:
        query: Search query string.

    Returns:
        Dict with status, source, query, results, and optional error.
    """
    register("callTavily", {"query": query})
    if not query:
        return {
            "status": "error",
            "source": "tavily",
            "query": query,
            "results": [],
            "error": "Query is required",
        }

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {
            "status": "error",
            "source": "tavily",
            "query": query,
            "results": [],
            "error": "Missing TAVILY_API_KEY in environment",
        }

    try:
        response = await httpsClient.post(
            url="https://api.tavily.com/search", 
            headers={"Authorization": f"Bearer {api_key}"}, 
            json={"query": query, "search_depth": "basic", "max_results": 5})

        response.raise_for_status()
    except (httpx.HTTPStatusError, httpx.ConnectError, httpx.ReadTimeout) as e:
        return {
            "status": "error",
            "source": "tavily",
            "query": query,
            "results": [],
            "error": str(e),
        }

    res = response.json()

    results = res.get("results", [])

    return {
        "status": "success",
        "source": "tavily",
        "query": query,
        "results": results,
        "error": None,
    }


async def callOpenAlex(query: str) -> dict[str, Any]:
    """Search scholarly works on OpenAlex.

    Use this for academic papers, citations, authors, and research literature.

    Args:
        query: Search query string (topic, title, or keywords).

    Returns:
        Dict with status, source, query, results, and optional error.
    """
    register("callOpenAlex", {"query": query})
    # OpenAlex is public; mailto is recommended for polite pool.
    mailto = os.getenv("OPENALEX_MAILTO", "")

    if not query:
        return {
            "status": "error",
            "source": "openalex",
            "query": query,
            "results": [],
            "error": "Query is required",
        }
    
    if not mailto:
        return {
            "status": "error",
            "source": "openalex",
            "query": query,
            "results": [],
            "error": "OPENALEX_MAILTO was not provided by user",
        }

    try:
        response = await httpsClient.get(
            url="https://api.openalex.org/works", 
            params={"search": query, "per_page": 5, "mailto": mailto})

        response.raise_for_status()
    except (httpx.HTTPStatusError, httpx.ConnectError, httpx.ReadTimeout) as e:
        return {
            "status": "error",
            "source": "openalex",
            "query": query,
            "results": [],
            "error": str(e),
        }

    res = response.json()

    results = res.get("results", [])

    return {
        "status": "success",
        "source": "openalex",
        "query": query,
        "results": results,
        "error": None,
    }


async def callWikiData(query: str) -> dict[str, Any]:
    """Search structured entities on Wikidata.

    Use this for facts about people, places, organizations, and linked identifiers.

    Args:
        query: Entity or concept to look up.

    Returns:
        Dict with status, source, query, results, and optional error.
    """
    register("callWikiData", {"query": query})
    if not query:
        return {
            "status": "error",
            "source": "wikidata",
            "query": query,
            "results": [],
            "error": "Query is required",
        }

    try:
        response = await httpsClient.get(
            url="https://www.wikidata.org/w/api.php", 
            params={
                "action": "wbsearchentities",
                "search": query,
                "language": "en",
                "format": "json",
                "limit": 5,
            })

        response.raise_for_status()
    except (httpx.HTTPStatusError, httpx.ConnectError, httpx.ReadTimeout) as e:
        return {
            "status": "error",
            "source": "wikidata",
            "query": query,
            "results": [],
            "error": str(e),
        }

    res = response.json()

    results = res.get("search", [])

    return {
        "status": "success",
        "source": "wikidata",
        "query": query,
        "results": results,
        "error": None,
    }
