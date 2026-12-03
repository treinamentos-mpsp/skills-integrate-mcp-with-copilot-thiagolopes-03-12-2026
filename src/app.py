"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware import Middleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split(":", maxsplit=1)
        expected_digest = bytes.fromhex(digest_hex)
        actual_digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 310_000
        )
        return hmac.compare_digest(actual_digest, expected_digest)
    except (ValueError, TypeError):
        return False


def normalize_email(email: str) -> str:
    normalized_email = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized_email):
        raise HTTPException(status_code=422, detail="A valid email address is required")
    return normalized_email


class Credentials(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)


def load_staff_users() -> dict:
    try:
        configured_users = json.loads(os.getenv("STAFF_USERS_JSON", "[]"))
    except json.JSONDecodeError as error:
        raise RuntimeError("STAFF_USERS_JSON must contain valid JSON") from error

    if not isinstance(configured_users, list):
        raise RuntimeError("STAFF_USERS_JSON must be a JSON array")

    staff_users = {}
    for configured_user in configured_users:
        if not isinstance(configured_user, dict):
            raise RuntimeError("Each STAFF_USERS_JSON entry must be an object")

        role = configured_user.get("role")
        if role not in {"teacher", "club_consultant"}:
            raise RuntimeError("Staff roles must be teacher or club_consultant")

        email = normalize_email(configured_user.get("email", ""))
        password = configured_user.get("password", "")
        if not isinstance(password, str) or len(password) < 8:
            raise RuntimeError("Staff passwords must contain at least 8 characters")
        assigned_activities = configured_user.get("activities", [])
        if role == "club_consultant" and (
            not isinstance(assigned_activities, list)
            or not all(isinstance(activity, str) for activity in assigned_activities)
        ):
            raise RuntimeError("Consultant activities must be a JSON array of activity names")
        if email in staff_users:
            raise RuntimeError(f"Duplicate staff account: {email}")

        staff_users[email] = {
            "password_hash": hash_password(password),
            "role": role,
            "activities": assigned_activities if role == "club_consultant" else [],
        }

    return staff_users


app = FastAPI(
    title="Mergington High School API",
    description="API for viewing and signing up for extracurricular activities",
    middleware=[
        Middleware(
            SessionMiddleware,
            secret_key=os.getenv("SESSION_SECRET") or secrets.token_urlsafe(32),
            same_site="lax",
            https_only=os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true",
        )
    ],
)
users = load_staff_users()


def get_current_user(request: Request) -> dict:
    email = request.session.get("email")
    user = users.get(email)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {
        "email": email,
        "role": user["role"],
        "activities": user.get("activities", []),
    }


def require_activity_manager(
    activity_name: str,
    current_user: dict = Depends(get_current_user),
) -> dict:
    if current_user["role"] == "teacher":
        return current_user
    if (
        current_user["role"] == "club_consultant"
        and activity_name in current_user["activities"]
    ):
        return current_user
    raise HTTPException(status_code=403, detail="Insufficient permissions for this activity")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.post("/auth/register", status_code=201)
def register(credentials: Credentials, request: Request):
    email = normalize_email(credentials.email)
    if email in users:
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    users[email] = {"password_hash": hash_password(credentials.password), "role": "student"}
    request.session.clear()
    request.session["email"] = email
    return {"email": email, "role": "student"}


@app.post("/auth/login")
def login(credentials: Credentials, request: Request):
    email = normalize_email(credentials.email)
    user = users.get(email)
    if user is None or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    request.session.clear()
    request.session["email"] = email
    return {
        "email": email,
        "role": user["role"],
        "activities": user.get("activities", []),
    }


@app.post("/auth/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out"}


@app.get("/auth/me")
def get_session(current_user: dict = Depends(get_current_user)):
    return current_user


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(
    activity_name: str,
    email: str,
    current_user: dict = Depends(require_activity_manager),
):
    """Allow teachers to sign up a student for an activity."""
    email = normalize_email(email)
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(
    activity_name: str,
    email: str,
    current_user: dict = Depends(require_activity_manager),
):
    """Allow teachers to unregister a student from an activity."""
    email = normalize_email(email)
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is signed up
    if email not in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Remove student
    activity["participants"].remove(email)
    return {"message": f"Unregistered {email} from {activity_name}"}
