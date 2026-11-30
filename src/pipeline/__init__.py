"""Pipeline package."""
from src.pipeline.gater import Gater, GatingResult
from src.pipeline.normalizer import CompensationNormalizer
from src.pipeline.deduplicator import Deduplicator
from src.pipeline.matcher import SpanBlankingMatcher
from src.pipeline.skills_taxonomy import SkillsTaxonomyRegistry
from src.pipeline.geo_normalizer import GeoNormalizer, normalize_geo, GeoResult
from src.pipeline.role_classifier import RoleClassifier, classify_role, RoleClassification
from src.pipeline.content_reducer import ContentReducer
from src.pipeline.universal_extractor import UniversalURLExtractor, ExtractedPosting
from src.pipeline.learned_rates import LearnedRatesRegistry

__all__ = [
    "Gater",
    "GatingResult",
    "CompensationNormalizer",
    "Deduplicator",
    "SpanBlankingMatcher",
    "SkillsTaxonomyRegistry",
    "GeoNormalizer",
    "normalize_geo",
    "GeoResult",
    "RoleClassifier",
    "classify_role",
    "RoleClassification",
    "ContentReducer",
    "UniversalURLExtractor",
    "ExtractedPosting",
    "LearnedRatesRegistry",
]
