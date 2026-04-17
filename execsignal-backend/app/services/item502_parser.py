"""
item502_parser.py

Extracts executive change details from an SEC 8-K filing document that
contains an Item 5.02 section.  This is a best-effort regex heuristic —
it handles common filing patterns but does not cover every edge case.
"""

import re
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------

def _extract_item502_block(text: str) -> Optional[str]:
    """
    Slice out the text that belongs to Item 5.02 — body only (heading stripped).
    Stops at the next Item heading or end-of-document.
    Returns up to 4000 chars.
    """
    # Capture body after the heading line(s) that contain "Item 5.02"
    pattern = re.compile(
        r"Item\s+5\.02[^\n]*\n(.*?)(?=Item\s+\d+\.\d+|SIGNATURE|$)",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(text)
    if match:
        # group(1) is the body without the "Item 5.02 ..." heading line
        body = match.group(1).strip()
        return body[:4000] if body else match.group(0)[:4000]

    # Fallback: grab a window starting just after the first "Item 5.02" line
    upper = text.upper()
    idx = upper.find("ITEM 5.02")
    if idx == -1:
        return None
    # Skip to end of that line
    newline_idx = text.find("\n", idx)
    start = newline_idx + 1 if newline_idx != -1 else idx
    return text[start: start + 4000]


# Common role titles seen in 8-K Item 5.02 filings.
# ORDER MATTERS: more-specific patterns must come before shorter ones
# (e.g. "Chief Executive Officer" before bare "Director").
_ROLE_PATTERNS = [
    r"Chief\s+Executive\s+Officer",
    r"Chief\s+Financial\s+Officer",
    r"Chief\s+Operating\s+Officer",
    r"Chief\s+Technology\s+Officer",
    r"Chief\s+Marketing\s+Officer",
    r"Chief\s+Legal\s+Officer",
    r"Chief\s+Revenue\s+Officer",
    r"Chief\s+People\s+Officer",
    r"Chief\s+\w+\s+Officer",           # catch other C-suite variants
    r"Principal\s+(?:Executive|Financial|Accounting)\s+Officer",
    r"Executive\s+Vice\s+President",
    r"Senior\s+Vice\s+President",
    r"Vice\s+President",
    r"President(?:\s+and\s+(?:Chief\s+Executive\s+Officer|CEO))?",
    r"General\s+Counsel",
    r"Board\s+(?:of\s+Directors|Chair(?:man|woman|person)?)",
    r"(?<!\w)Director(?!\w)",           # standalone word only, avoids "Directors" in heading
]
_ROLE_RE = re.compile("|".join(_ROLE_PATTERNS), re.IGNORECASE)

# Patterns that suggest appointment vs. departure
_APPOINT_RE = re.compile(
    r"\b(appoint(?:ed|ment)|named|elected|hired|promoted|became|will\s+serve|effective)\b",
    re.IGNORECASE,
)
_DEPART_RE = re.compile(
    r"\b(resign(?:ed|ation)|departed?|terminat(?:ed|ion)|stepped?\s+down|retired?|left)\b",
    re.IGNORECASE,
)
_INTERIM_RE = re.compile(r"\binterim\b", re.IGNORECASE)

# Simple name heuristic: "First Last" capitalised pair, 2-4 words
_NAME_RE = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z]\.?)?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b")


def _detect_change_type(block: str) -> str:
    if _INTERIM_RE.search(block):
        return "interim"
    appoint_score = len(_APPOINT_RE.findall(block))
    depart_score = len(_DEPART_RE.findall(block))
    if depart_score > appoint_score:
        return "departed"
    return "appointed"


def _extract_role(block: str) -> str:
    match = _ROLE_RE.search(block)
    if match:
        return match.group(0).strip()
    return "Executive"


def _extract_name(block: str, role: str) -> str:
    """
    Try to find a person's name near the role mention.
    Strategy: look for a capitalised name within 150 chars before/after the role.
    """
    role_match = re.search(re.escape(role), block, re.IGNORECASE)
    if role_match:
        window_start = max(0, role_match.start() - 150)
        window_end = min(len(block), role_match.end() + 150)
        window = block[window_start:window_end]
        name_matches = _NAME_RE.findall(window)
        # Filter out obvious non-names
        stopwords = {"Item", "Form", "Securities", "Exchange", "Commission", "Company"}
        for candidate in name_matches:
            parts = candidate.split()
            if len(parts) >= 2 and parts[0] not in stopwords and parts[-1] not in stopwords:
                return candidate
    # Fallback: first capitalised pair in the whole block
    name_matches = _NAME_RE.findall(block)
    if name_matches:
        return name_matches[0]
    return "Unknown Executive"


# -----------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------

def parse_item502(doc_text: str) -> Optional[Dict[str, Any]]:
    """
    Parse an 8-K document for Item 5.02 executive change details.

    Returns a dict with keys:
        executive_name, role, change_type, item_502_text
    or None if Item 5.02 is not found / cannot be parsed.
    """
    block = _extract_item502_block(doc_text)
    if not block:
        logger.debug("parse_item502: no Item 5.02 block found")
        return None

    role = _extract_role(block)
    change_type = _detect_change_type(block)
    executive_name = _extract_name(block, role)

    logger.debug(
        "parse_item502: name=%s role=%s change_type=%s",
        executive_name,
        role,
        change_type,
    )

    return {
        "executive_name": executive_name,
        "role": role,
        "change_type": change_type,
        "item_502_text": block,
    }
