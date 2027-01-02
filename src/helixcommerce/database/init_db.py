from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from .connection import engine, Base, SessionLocal
from .models import Business, slugify


def generate_unique_slug(db: Session, name: str, exclude_id: int | None = None) -> str:
    base_slug = slugify(name)
    candidate = base_slug
    counter = 2

    while True:
        query = db.query(Business).filter(Business.slug == candidate)
        if exclude_id is not None:
            query = query.filter(Business.id != exclude_id)
        if query.first() is None:
            return candidate
        candidate = f"{base_slug}-{counter}"
        counter += 1


def _table_columns(table_name: str) -> set[str]:
    inspector = inspect(engine)
    if not inspector.has_table(table_name):
        return set()
    return {col["name"] for col in inspector.get_columns(table_name)}


def _migrate_users_nullable_business_id() -> None:
    """Rebuild SQLite users table if business_id is still NOT NULL."""
    inspector = inspect(engine)
    if not inspector.has_table("users"):
        return

    columns = {col["name"]: col for col in inspector.get_columns("users")}
    biz_col = columns.get("business_id")
    if biz_col is None or biz_col.get("nullable", True):
        return

    with engine.begin() as conn:
        conn.execute(text("PRAGMA foreign_keys=OFF"))
        conn.execute(
            text(
                """
                CREATE TABLE users_new (
                    id INTEGER NOT NULL PRIMARY KEY,
                    full_name VARCHAR(150) NOT NULL,
                    email VARCHAR(150) NOT NULL UNIQUE,
                    hashed_password VARCHAR(255) NOT NULL,
                    role VARCHAR(50) NOT NULL DEFAULT 'owner',
                    is_active BOOLEAN NOT NULL DEFAULT 1,
                    business_id INTEGER REFERENCES businesses(id)
                )
                """
            )
        )
        has_is_active = "is_active" in columns
        active_expr = "is_active" if has_is_active else "1"
        conn.execute(
            text(
                f"""
                INSERT INTO users_new (id, full_name, email, hashed_password, role, is_active, business_id)
                SELECT id, full_name, email, hashed_password, role, {active_expr}, business_id FROM users
                """
            )
        )
        conn.execute(text("DROP TABLE users"))
        conn.execute(text("ALTER TABLE users_new RENAME TO users"))
        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_users_business_id ON users (business_id)"))
        conn.execute(text("PRAGMA foreign_keys=ON"))


def ensure_schema() -> None:
    """Create missing tables and apply idempotent SQLite column upgrades."""
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name != "sqlite":
        return

    biz_cols = _table_columns("businesses")
    with engine.begin() as conn:
        if "slug" not in biz_cols:
            conn.execute(text("ALTER TABLE businesses ADD COLUMN slug VARCHAR(160)"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_businesses_slug ON businesses (slug)"))
        if "tone" not in biz_cols:
            conn.execute(
                text(
                    "ALTER TABLE businesses ADD COLUMN tone VARCHAR(120) NOT NULL DEFAULT 'friendly and professional'"
                )
            )
        if "status" not in biz_cols:
            conn.execute(
                text(
                    "ALTER TABLE businesses ADD COLUMN status VARCHAR(30) NOT NULL DEFAULT 'active'"
                )
            )

    user_cols = _table_columns("users")
    if "is_active" not in user_cols and user_cols:
        with engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1")
            )

    _migrate_users_nullable_business_id()

    # Backfill slugs for any pre-existing businesses.
    db = SessionLocal()
    try:
        missing_slugs = db.query(Business).filter(Business.slug.is_(None)).all()
        for business in missing_slugs:
            business.slug = generate_unique_slug(db, business.name, exclude_id=business.id)
        if missing_slugs:
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    ensure_schema()
    print("Database schema ready!")
