"""Supabase staff authentication and Streamlit session helpers."""

from dataclasses import dataclass
from time import time
from typing import Any

import streamlit as st

from database.connection import (
    create_authenticated_supabase_client,
    get_supabase_client,
)


VALID_ROLES = {"admin", "manager", "cashier"}


@dataclass(frozen=True)
class StaffSession:
    user_id: str
    full_name: str
    role: str
    access_token: str
    refresh_token: str
    expires_at: float


def login_staff(email: str, password: str) -> tuple[StaffSession | None, str | None]:
    """Authenticate a staff email/password and retrieve the active public profile."""

    email = email.strip().lower()
    if not email or "@" not in email or not password:
        return None, "Enter a valid email address and password."
    if len(password) > 1024:
        return None, "Password is too long."

    client = get_supabase_client()
    try:
        response = client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
    except Exception:
        return None, "Invalid email or password."

    session = response.session
    user = response.user
    if session is None or user is None:
        return None, "Authentication did not return a valid session."

    authenticated_client = create_authenticated_supabase_client(
        session.access_token,
        session.refresh_token,
    )
    try:
        profile_response = (
            authenticated_client.table("users")
            .select("user_id, full_name, role, is_active")
            .eq("user_id", user.id)
            .execute()
        )
    except Exception:
        return None, "Unable to verify your staff account."

    profiles = profile_response.data or []
    if len(profiles) != 1:
        return None, "No staff profile is linked to this account."

    profile = profiles[0]
    if not profile.get("is_active"):
        authenticated_client.auth.sign_out()
        return None, "This staff account has been disabled."

    role = profile.get("role")
    if role not in VALID_ROLES:
        authenticated_client.auth.sign_out()
        return None, "This staff account has an invalid role."

    expires_at = getattr(session, "expires_at", None)
    if expires_at is None:
        expires_at = time() + 3600

    return (
        StaffSession(
            user_id=str(profile["user_id"]),
            full_name=str(profile["full_name"]),
            role=str(role),
            access_token=session.access_token,
            refresh_token=session.refresh_token,
            expires_at=float(expires_at),
        ),
        None,
    )


def save_staff_session(staff_session: StaffSession) -> None:
    """Save the staff session and clear stale session keys first."""

    st.session_state["staff_session"] = staff_session


def get_staff_session() -> StaffSession | None:
    """Return the current staff session when it is present and unexpired."""

    session = st.session_state.get("staff_session")
    if not isinstance(session, StaffSession):
        return None
    if is_session_expired(session):
        clear_staff_session()
        return None
    return session


def is_session_expired(session: StaffSession, now: float | None = None) -> bool:
    """Return whether the access-token expiry has passed."""

    return session.expires_at <= (time() if now is None else now)


def should_refresh_session(session: StaffSession, now: float | None = None) -> bool:
    """Return whether a refresh should be attempted near token expiry."""

    current = time() if now is None else now
    return 0 < session.expires_at - current <= 300


def refresh_staff_session(session: StaffSession) -> tuple[StaffSession | None, str | None]:
    """Refresh an existing staff session without re-entering credentials."""

    client = get_supabase_client()
    try:
        response = client.auth.refresh_session(session.refresh_token)
    except Exception:
        clear_staff_session()
        return None, "Your session expired. Please sign in again."

    refreshed = response.session
    if refreshed is None:
        clear_staff_session()
        return None, "Your session expired. Please sign in again."

    expires_at = getattr(refreshed, "expires_at", None)
    if expires_at is None:
        expires_at = time() + 3600

    updated = StaffSession(
        user_id=session.user_id,
        full_name=session.full_name,
        role=session.role,
        access_token=refreshed.access_token,
        refresh_token=refreshed.refresh_token,
        expires_at=float(expires_at),
    )
    save_staff_session(updated)
    return updated, None


def logout_staff() -> None:
    """Sign out Supabase and remove all application session state."""

    session = get_staff_session()
    if session is not None:
        try:
            client = create_authenticated_supabase_client(
                session.access_token,
                session.refresh_token,
            )
            client.auth.sign_out()
        except Exception:
            pass
    clear_staff_session()


def clear_staff_session() -> None:
    """Remove staff identity and authentication state from Streamlit."""

    st.session_state.pop("staff_session", None)


def get_authenticated_database_client(session: StaffSession) -> Any:
    """Return a database client carrying this staff member's JWT."""

    return create_authenticated_supabase_client(
        session.access_token,
        session.refresh_token,
    )
