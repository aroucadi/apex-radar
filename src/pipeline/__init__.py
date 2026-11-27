"""Pipeline package."""
from src.pipeline.gater import Gater, GatingResult
from src.pipeline.normalizer import CompensationNormalizer
from src.pipeline.deduplicator import Deduplicator
from src.pipeline.matcher import SpanBlankingMatcher, extract_skills
from src.pipeline.skills_taxonomy import SkillsTaxonomyRegistry
from src.pipeline.geo_normalizer import GeoNormalizer, normalize_geo, GeoResult
from src.pipeline.role_classifier import RoleClassifier, classify_role, RoleClassification

__all__ = [
    "Gater",
    "GatingResult",
    "CompensationNormalizer",
    "Deduplicator",
    "SpanBlankingMatcher",
    "extract_skills",
    "SkillsTaxonomyRegistry",
    "GeoNormalizer",
    "normalize_geo",
    "GeoResult",
    "RoleClassifier",
    "classify_role",
    "RoleClassification",
]
