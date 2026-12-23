from collections.abc import AsyncGenerator
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Session

from app.core.config import get_settings

settings = get_settings()

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif settings.DB_APP_ROLE:
    connect_args = {"server_settings": {"role": settings.DB_APP_ROLE}}

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    connect_args=connect_args,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


_SET_SCHOOL = text("SELECT set_config('app.current_school_id', :sid, true)")


@event.listens_for(Session, "after_begin")
def _apply_rls_context(session: Session, _transaction, connection) -> None:
    """The setting is transaction-local, so re-apply it to transactions begun after a commit."""
    school_id = session.info.get("rls_school_id")
    if school_id and connection.dialect.name == "postgresql":
        connection.execute(_SET_SCHOOL, {"sid": school_id})


async def set_rls_context(session: AsyncSession, school_id: str | None) -> None:
    """Restrict this session to one school through PostgreSQL RLS (no-op on other databases)."""
    if not school_id:
        return
    session.info["rls_school_id"] = str(school_id)
    if engine.dialect.name == "postgresql":
        await session.execute(_SET_SCHOOL, {"sid": str(school_id)})


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
