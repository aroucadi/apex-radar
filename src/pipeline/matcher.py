"""Pure-Python Span-Blanking Regex Matcher.

Extracts professional skills and technologies from unstructured mandate text
using longest-match-first ordering and character span blanking to prevent
substring collisions (e.g. 'sql' inside 'postgresql', 'java' inside 'javascript',
'lora' inside 'lorawan', 'c' inside 'cloud').

Zero external runtime dependencies (pure Python standard library: re, typing).
Supports autonomous runtime skill registration and dynamic regex recompilation.
"""

import re
from typing import Any
from src.pipeline.skills_taxonomy import SkillsTaxonomyRegistry


class SpanBlankingMatcher:
    """High-precision entity extraction engine using whitespace span-blanking token masking."""

    R_CONTEXT = re.compile(
        r"(?:python|sql|statistics?|analys|sprachen|languages|matlab|sas|data\s*science|machine\s*learning)",
        re.I,
    )

    def __init__(self, registry: SkillsTaxonomyRegistry | None = None):
        self.registry = registry or SkillsTaxonomyRegistry()
        self._compiled_patterns: list[tuple[str, re.Pattern]] = []
        self._compile_patterns()

    def _compile_patterns(self) -> None:
        """Compile regexes sorted descending by alias length for longest-match-first resolution."""
        all_skills = self.registry.get_all_skills()
        raw_patterns: list[tuple[str, str]] = []

        for skill, d in all_skills.items():
            for alias in d.get("aliases", []):
                raw_patterns.append((skill, alias))

        # Longest alias first ensures multi-word and composite entities match before single tokens
        raw_patterns.sort(key=lambda p: -len(p[1]))

        compiled: list[tuple[str, re.Pattern]] = []
        for skill, alias in raw_patterns:
            try:
                compiled.append((skill, re.compile(alias, re.I)))
            except re.error:
                # Fallback to escaped boundary if regex was malformed
                compiled.append((skill, re.compile(r"\b" + re.escape(alias) + r"\b", re.I)))

        self._compiled_patterns = compiled

    def register_skill(self, skill_name: str, category: str, aliases: list[str]) -> None:
        """Dynamically learn and register a new skill into taxonomy and recompile matcher."""
        self.registry.register_skill(skill_name, category, aliases)
        self._compile_patterns()

    def extract(self, text: str) -> list[str]:
        """Extract all matched skill identifiers from text with span blanking."""
        if not text:
            return []

        remaining = text.lower()
        found: list[str] = []

        for skill, rx in self._compiled_patterns:
            m = rx.search(remaining)
            if not m:
                continue

            # Contextual guardrails for single-letter language entities
            if skill == "r_lang" and not self.R_CONTEXT.search(text):
                continue

            found.append(skill)

            # Span-blanking: replace matched slice with whitespace of exact same length
            # This preserves string indices while preventing shorter tokens from matching within it
            remaining = (
                remaining[:m.start()]
                + (" " * (m.end() - m.start()))
                + remaining[m.end():]
            )

        return sorted(set(found))

    def extract_with_categories(self, text: str) -> list[dict[str, str]]:
        """Extract skills with their respective functional domain categories."""
        skills = self.extract(text)
        return [
            {
                "skill": s,
                "category": self.registry.get_category(s),
            }
            for s in skills
        ]

    def match_competencies(self, competencies: list[str], text: str) -> list[str]:
        """Match arbitrary user competencies against text using span-blanking to eliminate false collisions."""
        if not competencies or not text:
            return []

        # Deduplicate while preserving original casing
        unique_comps: list[str] = []
        seen = set()
        for c in competencies:
            clean = c.strip()
            if clean and clean.lower() not in seen:
                seen.add(clean.lower())
                unique_comps.append(clean)

        # Longest match first prevents collisions (e.g. PostgreSQL before SQL, JavaScript before Java)
        unique_comps.sort(key=lambda x: -len(x))

        remaining = text.lower()
        matched: list[str] = []

        for comp in unique_comps:
            c_low = comp.lower()

            # Handle special symbols in languages/frameworks
            if c_low == "c++":
                rx = re.compile(r"\bc\+\+\b", re.I)
            elif c_low == "c#":
                rx = re.compile(r"\bc#\b", re.I)
            elif c_low == ".net":
                rx = re.compile(r"\b\.net\b", re.I)
            elif c_low == "r":
                if not self.R_CONTEXT.search(text):
                    continue
                rx = re.compile(r"(?<=[ ,/(])r(?=[ ,/)])", re.I)
            elif len(c_low) == 1:
                rx = re.compile(r"\b" + re.escape(c_low) + r"\b", re.I)
            else:
                rx = re.compile(r"\b" + re.escape(c_low) + r"\b", re.I)

            m = rx.search(remaining)
            if m:
                matched.append(comp)
                # Blank out matched span with whitespace of identical length
                remaining = (
                    remaining[:m.start()]
                    + (" " * (m.end() - m.start()))
                    + remaining[m.end():]
                )

        return matched

    def categorise(self, skill: str) -> str:
        """Return the category for a given skill key."""
        return self.registry.get_category(skill)


# Global singleton instance for high-throughput pipeline execution
_default_matcher = SpanBlankingMatcher()


def extract_skills(text: str) -> list[str]:
    """Module-level utility to extract skills from text using default span-blanking matcher."""
    return _default_matcher.extract(text)
