"""Content Reducer and Layout-Agnostic Webpage Sanitizer.

Strips navigational menus, footers, script/style tags, cookie dialogs, and tracking
bloat from raw HTML to produce dense, clean markdown text suitable for fast,
cost-effective LLM structured extraction.
"""

import re
from typing import ClassVar
from bs4 import BeautifulSoup


class ContentReducer:
    """Strips boilerplate and extracts the core textual payload of any webpage."""

    UNWANTED_TAGS: ClassVar[tuple[str, ...]] = (
        "script",
        "style",
        "noscript",
        "svg",
        "header",
        "footer",
        "nav",
        "aside",
        "form",
        "button",
        "iframe",
    )

    UNWANTED_CLASSES_OR_IDS: ClassVar[tuple[str, ...]] = (
        "cookie",
        "banner",
        "footer",
        "header",
        "nav",
        "navbar",
        "menu",
        "sidebar",
        "social",
        "share",
        "login",
        "signup",
        "modal",
        "popup",
    )

    @classmethod
    def reduce_html(cls, raw_html: str, max_chars: int = 15000) -> str:
        """Sanitize raw HTML into clean, dense text for LLM extraction."""
        if not raw_html or not raw_html.strip():
            return ""

        soup = BeautifulSoup(raw_html, "html.parser")

        # 1. Remove unwanted tags
        for tag in soup.find_all(cls.UNWANTED_TAGS):
            tag.decompose()

        # 2. Decompose common banner/nav/footer elements by class/id substring
        for elem in list(soup.find_all(True)):
            if elem is None or elem.attrs is None:
                continue
            elem_classes = " ".join(elem.get("class", []) or []).lower()
            elem_id = str(elem.get("id", "") or "").lower()
            for pattern in cls.UNWANTED_CLASSES_OR_IDS:
                if pattern in elem_classes or pattern in elem_id:
                    elem.decompose()
                    break

        # 3. Extract text with clean spacing
        text = soup.get_text(separator="\n", strip=True)

        # 4. Collapse repetitive blank lines and excessive whitespace
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = text.strip()

        # 5. Bound maximum length to control token consumption
        if len(text) > max_chars:
            text = text[:max_chars]

        return text
