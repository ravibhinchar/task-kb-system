from app.db.session import Base, engine, SessionLocal
from app import models
from app.core.security import hash_password


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # seed roles
        role_names = ["admin", "user"]
        for name in role_names:
            if not db.query(models.Role).filter_by(name=name).first():
                db.add(models.Role(name=name))
        db.commit()

        admin_role = db.query(models.Role).filter_by(name="admin").first()
        user_role = db.query(models.Role).filter_by(name="user").first()

        # seed a default admin + a default user so the app is usable immediately
        if not db.query(models.User).filter_by(email="admin@example.com").first():
            db.add(models.User(
                name="Admin",
                email="admin@example.com",
                password_hash=hash_password("Admin@123"),
                role_id=admin_role.id,
            ))
        if not db.query(models.User).filter_by(email="user@example.com").first():
            db.add(models.User(
                name="Demo User",
                email="user@example.com",
                password_hash=hash_password("User@123"),
                role_id=user_role.id,
            ))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized with roles + seed users (admin@example.com / Admin@123, user@example.com / User@123)")
