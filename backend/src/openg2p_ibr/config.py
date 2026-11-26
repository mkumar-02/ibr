from openg2p_fastapi_common.config import Settings as BaseSettings
from pydantic_settings import SettingsConfigDict

from . import __version__


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ibr_",
        env_file=".env",
        extra="allow",
    )

    # Platform 4-API audience pattern (one image; mount per audience).
    # partner — PBMS / SP-MIS write + /enrolled
    # staff   — registry/staff read of enrolments/benefits
    # all     — everything (local/dev default)
    api_audience: str = "all"

    openapi_title: str = "OpenG2P Integrated Beneficiary Registry"
    openapi_description: str = """
        Cross-programme ledger of enrolments and benefits (DCI IBR).

        Partners (PBMS / SP-MIS) publish enrolment and benefit updates.
        Staff and registry extensions read enrolments/benefits by identifier.
        """
    openapi_version: str = __version__

    db_driver: str = "postgresql+asyncpg"
    db_username: str = "ibr"
    db_password: str = "ibr"
    db_hostname: str = "localhost"
    db_port: int = 5432
    db_dbname: str = "ibr_db"

    # Statuses that count as "yes" for /enrolled (Decision 5 default)
    enrolled_statuses: str = "active,reinstated"

    # Partner JWS via Partner Management — off for early Phase 1 local slice
    partner_auth_enabled: bool = False

    @property
    def enrolled_status_set(self) -> set[str]:
        return {s.strip().lower() for s in self.enrolled_statuses.split(",") if s.strip()}
