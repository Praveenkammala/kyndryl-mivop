from app.core.database import Base, SessionLocal, engine
from app.models.entities import Tenant
from app.services.intelligence_engine import run_full_intelligence
from app.services.modernization_engine import assess_modernization
from app.services.seed_service import seed_all


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        res = seed_all(db)
        for t in db.query(Tenant).all():
            run_full_intelligence(db, t.id)
            assess_modernization(db, t.id)
        print(f"Seed complete: {res}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
