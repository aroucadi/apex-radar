"""Multi-tenant User Profile and Workspace Data Models."""

from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, Field


class TargetPersona(BaseModel):
    """Calibrated target archetype for candidate."""

    title: str
    focus: str
    keywords: list[str] = Field(default_factory=list)


class UserProfile(BaseModel):
    """Dynamic candidate profile extracted from CV/LinkedIn or configured in cockpit."""

    user_id: str
    name: str
    headline: str
    location: str = "Europe / Remote"
    years_experience: str = "10+"
    target_industry: str = "General"  # Audit & Risk, Finance, AI & Data, Engineering, Operations, Healthcare, Legal
    preferred_workplace: list[str] = Field(
        default_factory=lambda: ["remote", "hybrid", "onsite"]
    )  # User choice: remote, hybrid, onsite, any
    preferred_contract_types: list[str] = Field(
        default_factory=lambda: ["contract", "freelance", "permanent", "interim", "fractional"]
    )
    target_contract_types: list[str] = Field(
        default_factory=lambda: ["B2B", "Freelance", "Contract", "Fractional", "Interim"]
    )
    preferred_regions: list[str] = Field(
        default_factory=lambda: ["switzerland", "europe_uk", "gcc_mena", "global"]
    )
    target_day_rate_eur: float = 700.0
    target_annual_salary_eur: float = 120000.0
    core_competencies: list[str] = Field(default_factory=list)
    flagship_achievements: list[str] = Field(default_factory=list)
    previous_clients_employers: list[str] = Field(default_factory=list)
    target_personas: dict[str, TargetPersona] = Field(default_factory=dict)
    raw_cv_text: str = ""
    is_demo: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_candidate_profile_dict(self) -> dict[str, Any]:
        """Convert into the dictionary structure expected by evaluators and pitch generators."""
        personas_dict = {}
        for k, p in self.target_personas.items():
            personas_dict[k] = {
                "title": p.title,
                "focus": p.focus,
                "keywords": p.keywords,
            }
        return {
            "name": self.name,
            "headline": self.headline,
            "location": self.location,
            "years_experience": self.years_experience,
            "target_industry": self.target_industry,
            "preferred_workplace": self.preferred_workplace,
            "preferred_contract_types": self.preferred_contract_types,
            "target_day_rate_eur": self.target_day_rate_eur,
            "target_contract_types": self.target_contract_types,
            "core_competencies": self.core_competencies,
            "flagship_achievements": self.flagship_achievements,
            "previous_clients_employers": self.previous_clients_employers,
            "target_personas": personas_dict,
        }
