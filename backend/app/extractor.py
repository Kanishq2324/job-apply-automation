"""Small, deliberately conservative public job-posting extractor.

Only fetch public HTTPS pages. This is a local development MVP, not a fully
hardened URL-fetching service; enforce network egress restrictions before deploying.
"""

import ipaddress
import json
import re
import socket
from dataclasses import dataclass
from urllib.parse import urlsplit

import httpx
from bs4 import BeautifulSoup

MAX_HTML_BYTES = 1_000_000


class ExtractionError(Exception):
    pass


@dataclass
class ExtractedJob:
    title: str
    company: str
    location: str
    description: str
    source: str


def validate_public_job_url(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        raise ExtractionError("Use a public HTTPS job-posting URL (no credentials in URL).")
    if parts.port not in (None, 443):
        raise ExtractionError("Only the standard HTTPS port is supported.")
    if parts.hostname.lower() == "localhost" or parts.hostname.lower().endswith(".localhost"):
        raise ExtractionError("Local URLs cannot be analyzed.")
    try:
        info = socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ExtractionError("Couldn't resolve the website hostname.") from exc
    if not info:
        raise ExtractionError("Couldn't resolve the website hostname.")
    for result in info:
        addr = ipaddress.ip_address(result[4][0])
        if not addr.is_global:
            raise ExtractionError("Private or internal network URLs are not allowed.")


def _clean_text(value: str) -> str:
    soup = BeautifulSoup(value or "", "html.parser")
    return "\n".join(line for line in (x.strip() for x in soup.get_text("\n").splitlines()) if line)


def _iter_json_objects(obj):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from _iter_json_objects(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from _iter_json_objects(value)


def _is_job_posting(obj: dict) -> bool:
    types = obj.get("@type", [])
    return "JobPosting" in ([types] if isinstance(types, str) else types)


def _as_name(value) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return str(value.get("name", "")).strip()
    return ""


def _get_location(value) -> str:
    if isinstance(value, list):
        return ", ".join(filter(None, (_get_location(v) for v in value)))
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        addr = value.get("address", value)
        if isinstance(addr, dict):
            parts = [addr.get(k) for k in ("addressLocality", "addressRegion", "addressCountry")]
            return ", ".join(str(x) for x in parts if isinstance(x, str) and x.strip())
        return _as_name(addr)
    return ""


def parse_job_html(html: str) -> ExtractedJob:
    soup = BeautifulSoup(html, "html.parser")
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            parsed = json.loads(script.string or script.get_text())
        except (json.JSONDecodeError, TypeError):
            continue
        for node in _iter_json_objects(parsed):
            if not _is_job_posting(node):
                continue
            description = _clean_text(str(node.get("description", "")))
            if not description:
                continue
            return ExtractedJob(
                title=str(node.get("title", "Untitled role")).strip(),
                company=_as_name(node.get("hiringOrganization")) or "Not specified",
                location=_get_location(node.get("jobLocation")) or _get_location(node.get("applicantLocationRequirements")) or "Not specified",
                description=description[:30000],
                source="structured_job_posting",
            )

    # Basic fallback for public static job pages. JS-only pages may need Playwright later.
    for tag in soup.select("script, style, nav, footer, header, aside, form"):
        tag.decompose()
    main = soup.select_one("main, article, [role=main]") or soup.body
    if not main:
        raise ExtractionError("This page didn't contain readable job content.")
    description = _clean_text(str(main))
    if len(description) < 120:
        raise ExtractionError("Couldn't extract a usable job description. This site may require JavaScript or login.")
    title_el = soup.find("h1")
    # Fall back to original page's title separately: some pages have only one H1.
    title = title_el.get_text(" ", strip=True) if title_el else "Job posting"
    title = re.sub(r"\s+", " ", title).strip()
    return ExtractedJob(title=title, company="Not specified", location="Not specified",
                        description=description[:30000], source="html_fallback")


async def extract_job(url: str) -> ExtractedJob:
    validate_public_job_url(url)
    try:
        # No redirects: a destination must be validated independently before following.
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=False, trust_env=False) as client:
            async with client.stream("GET", url, headers={"User-Agent": "JobApplyAI-PortfolioMVP/0.1"}) as response:
                if 300 <= response.status_code < 400:
                    raise ExtractionError("This link redirects. Open its final public job URL and paste that instead.")
                response.raise_for_status()
                content_type = response.headers.get("content-type", "").lower()
                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    raise ExtractionError("The URL did not return an HTML page.")
                buf = bytearray()
                async for chunk in response.aiter_bytes():
                    buf.extend(chunk)
                    if len(buf) > MAX_HTML_BYTES:
                        raise ExtractionError("Page is too large for this starter extractor.")
                html = buf.decode(response.encoding or "utf-8", errors="replace")
    except httpx.HTTPError as exc:
        raise ExtractionError(f"Website request failed: {type(exc).__name__}") from exc
    return parse_job_html(html)
