from typing import Dict, Any

from src.software_company import SoftwareCompany
from src.config import Config

_company_instance: SoftwareCompany = None


def get_company(config: Config) -> SoftwareCompany:
    global _company_instance
    if _company_instance is None:
        _company_instance = SoftwareCompany(config)
    return _company_instance


def reset_company():
    global _company_instance
    _company_instance = None
