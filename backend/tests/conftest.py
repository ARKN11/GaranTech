import pytest
from sqlalchemy import event
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.session import make_engine


@pytest.fixture
def session():
    engine = make_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as db:
        yield db
    engine.dispose()
