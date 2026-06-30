"""Dev-only bootstrap: create all tables and seed the global default rubric.

For production use Alembic migrations instead:
    alembic revision --autogenerate -m "init"
    alembic upgrade head

Run with:  python -m scripts.bootstrap_dev
"""

from app.core.database import SessionLocal, engine
from app.models import Base
from app.services.seed import ensure_default_rubric


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        profile = ensure_default_rubric(db)
        print(f"Created tables and seeded default rubric: {profile.name} ({profile.id})")
    finally:
        db.close()


if __name__ == "__main__":
    main()
