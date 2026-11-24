"""Pipeline package."""
from src.pipeline.gater import Gater, GatingResult
from src.pipeline.normalizer import CompensationNormalizer
from src.pipeline.deduplicator import Deduplicator

__all__ = [
    "Gater",
    "GatingResult",
    "CompensationNormalizer",
    "Deduplicator",
]
