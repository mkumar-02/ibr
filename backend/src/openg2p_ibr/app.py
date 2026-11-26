# ruff: noqa: E402
import asyncio
import logging

from .config import Settings

_config = Settings.get_config()

from openg2p_fastapi_common.app import Initializer as BaseInitializer

from .controllers import PartnerController, StaffController
from .helpers import RequestResponseHelper
from .models import Benefit, Beneficiary, Enrolment, Programme
from .services import EnrolmentService, IngestService

_logger = logging.getLogger(_config.logging_default_logger_name)


class Initializer(BaseInitializer):
    def initialize(self, **kwargs):
        super().initialize(**kwargs)

        RequestResponseHelper()
        IngestService()
        EnrolmentService()

        audience = _config.api_audience
        partner = audience in ("partner", "all")
        staff = audience in ("staff", "all")
        _logger.info("IBR API audience: %s", audience)

        if partner:
            PartnerController().post_init()
        if staff:
            StaffController().post_init()

    def migrate_database(self, args):
        super().migrate_database(args)

        async def migrate():
            _logger.info("Migrating IBR database")
            for model in (Beneficiary, Programme, Enrolment, Benefit):
                await model.create_migrate()

        asyncio.run(migrate())
