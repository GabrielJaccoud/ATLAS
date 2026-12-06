"""Conservative source identity; identity is not independence or truth."""
from __future__ import annotations

import hashlib
import re
from urllib.parse import unquote, urlsplit, urlunsplit, parse_qsl, urlencode

_DOI = re.compile(r"^10\.\d{4,9}/\S+$", re.I)
_TRACKING = {"fbclid", "gclid", "mc_cid", "mc_eid"}


def source_key(value: str, *, identifier: bool = False) -> str | None:
    value = value.strip()
    if not value:
        return None
    doi = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", value, flags=re.I)
    if _DOI.fullmatch(unquote(doi)):
        return "doi:" + unquote(doi).casefold()
    try:
        url = urlsplit(value)
        if url.scheme.lower() in {"http", "https"} and url.hostname and not url.username:
            # Keep scheme, path, fragment, meaningful query and version information.
            params = parse_qsl(url.query, keep_blank_values=True)
            kept = [(k, v) for k, v in params if not (k.lower().startswith("utm_") or k.lower() in _TRACKING)]
            query = urlencode(kept) if len(kept) != len(params) else url.query
            return "url:" + urlunsplit((url.scheme.lower(), url.netloc.lower(), url.path or "/", query, url.fragment))
    except ValueError:
        pass
    return "id:" + value if identifier else None


def _document_url(key: str) -> bool:
    # Mutable feeds, program landing pages and multi-claim internal reports
    # must not collapse distinct stable identifiers solely on a shared URL.
    if key.startswith("doi:"):
        return True
    if not key.startswith("url:"):
        return False
    url = urlsplit(key.removeprefix("url:"))
    path = url.path.lower()
    if url.fragment or path.endswith((".json", ".txt", ".csv", ".xml")) or "/docs/research/reports/" in path:
        return False
    return bool(re.search(r"/(?:news|articles?|papers?|publications?)/", path)
                or re.search(r"20\d{2}-[01]\d-[0-3]\d", path))


def aliases(finding: dict) -> set[str]:
    sid = source_key(str(finding.get("source_id") or ""), identifier=True)
    url = source_key(str(finding.get("source_url") or ""))
    result = set()
    if sid:
        result.add(sid)
    if url and (url.startswith("doi:") or (not sid and _document_url(url))
                or (sid and _document_url(url) and "#" not in sid)):
        result.add(url)
    if not result:
        exact = str(finding.get("title", "")) + "\0" + str(finding.get("summary", "")) + "\0" + str(finding.get("source_url", ""))
        result.add("content:" + hashlib.sha256(exact.encode()).hexdigest())
    return result


class SourceIndex:
    """Keep all observed aliases and original record IDs; never delete evidence."""
    def __init__(self) -> None:
        self.keys: dict[str, set[str]] = {}

    def add(self, record_id: str, keys: set[str]) -> None:
        for key in keys:
            self.keys.setdefault(key, set()).add(record_id)

    def match(self, keys: set[str]) -> list[str]:
        return sorted({record_id for key in keys for record_id in self.keys.get(key, set())})

    def conflicts(self) -> dict[str, list[str]]:
        return {key: sorted(ids) for key, ids in self.keys.items() if len(ids) > 1}
