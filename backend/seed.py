"""
Run once to create the initial NP user account.
Usage: cd backend && python seed.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine, SessionLocal, Base
from app.models import NPUser, Baby, Appointment  # noqa: register models
from app.services.auth_service import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

DEFAULT_USERNAME = "np_admin"
DEFAULT_PASSWORD = "clinic2025"
DEFAULT_DISPLAY = "護理師"

existing = db.query(NPUser).filter(NPUser.username == DEFAULT_USERNAME).first()
if existing:
    print(f"User '{DEFAULT_USERNAME}' already exists. Skipping.")
else:
    user = NPUser(
        username=DEFAULT_USERNAME,
        password_hash=hash_password(DEFAULT_PASSWORD),
        display_name=DEFAULT_DISPLAY,
    )
    db.add(user)
    db.commit()
    print(f"Created user: {DEFAULT_USERNAME} / {DEFAULT_PASSWORD}")

db.close()
