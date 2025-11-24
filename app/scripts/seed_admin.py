from app.core.db import SessionLocal
from app.users.models import User
from app.core.security import hash_password

def seed_admin():
    db = SessionLocal()

    existing = db.query(User).filter(User.email == "admin@tms.com").first()
    if existing:
        print("Admin already exists")
        return

    admin = User(
        full_name="Super Admin",
        email="admin@tms.com",
        password_hash=hash_password("Admin@123"),
        is_active=True,
        role_id=1  # super admin role
    )
    
    db.add(admin)
    db.commit()
    print("Admin created successfully!")

if __name__ == "__main__":
    seed_admin()
