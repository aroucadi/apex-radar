"""Connectors package for external job boards."""

from src.connectors.base import BaseConnector
from src.connectors.europe_uk import EuropeUKConnector
from src.connectors.gcc_mena import GCCMenaConnector
from src.connectors.global_remote import GlobalRemoteConnector

__all__ = [
    "BaseConnector",
    "EuropeUKConnector",
    "GCCMenaConnector",
    "GlobalRemoteConnector",
]
