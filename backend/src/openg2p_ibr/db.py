from openg2p_fastapi_common.context import dbengine
from sqlalchemy.ext.asyncio import async_sessionmaker


def async_session() -> async_sessionmaker:
    """Session factory bound to the shared async engine from fastapi-common."""
    return async_sessionmaker(dbengine.get(), expire_on_commit=False)
