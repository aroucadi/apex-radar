"""Connectors package for external job boards and contract sources."""

from src.connectors.base import BaseConnector
from src.connectors.switzerland_dach import SwitzerlandDACHConnector
from src.connectors.dach_adzuna import AdzunaConnector
from src.connectors.europe_uk import EuropeUKConnector
from src.connectors.gcc_mena import GCCMenaConnector
from src.connectors.global_remote import GlobalRemoteConnector
from src.connectors.universal_ats import UniversalATSConnector

__all__ = [
    "BaseConnector",
    "SwitzerlandDACHConnector",
    "AdzunaConnector",
    "EuropeUKConnector",
    "GCCMenaConnector",
    "GlobalRemoteConnector",
    "UniversalATSConnector",
]
