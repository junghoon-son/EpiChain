"""
EpiChain - Blockchain-based Disease Reporting System

A decentralized system for labs to report disease data to CDC addresses
using blockchain transactions as counters.
"""

from .wallet import LabWallet
from .reporter import DiseaseReporter
from .config import CDCConfig
from .auth import CanvasAuth, get_canvas_bearer_token, get_canvas_auth_headers
from .canvas_patient_generator import CanvasPatientGenerator, generate_canvas_patients
from .covid_test_populator import CovidTestPopulator

__version__ = "0.1.0"
__all__ = [
    "LabWallet", "DiseaseReporter", "CDCConfig", 
    "CanvasAuth", "get_canvas_bearer_token", "get_canvas_auth_headers",
    "CanvasPatientGenerator", "generate_canvas_patients",
    "CovidTestPopulator"
]
