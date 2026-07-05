from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings

connect_args = {}
if "neon.tech" in settings.database_url or "sslmode" in settings.database_url:
    import ssl
    connect_args["ssl"] = ssl.create_default_context()

engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    connect_args=connect_args,
)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session():
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
