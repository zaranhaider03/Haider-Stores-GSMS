
"""Staff user management operations."""

from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from database.connection import get_supabase_admin_client
from auth.permissions import (
    can_assign_role,
    require_permission,
)
from services.master_data_service import DataAccessError


VALID_ROLES = {"admin", "manager", "cashier"}


class UserService:
    """Manage staff profiles and role assignments."""

    def __init__(self, session: StaffSession):
        require_permission(session.role, "staff.view")
        self.session = session
        self.client = get_authenticated_database_client(session)

    def list_users(self) -> list[dict[str, Any]]:
        """List staff profiles visible to the authenticated user."""

        try:
            response = (
                self.client.table("users")
                .select(
                    "user_id, full_name, role, is_active"
                )
                .order("full_name")
                .execute()
            )
            return response.data or []

        except Exception as exc:
            raise DataAccessError("Unable to load staff members.") from exc

    def update_staff_role(
        self,
        target_user_id: str,
        requested_role: str,
    ) -> None:
        """Validate and update another staff member's role."""

        if not can_assign_role(
            self.session.role,
            self.session.user_id,
            target_user_id,
            requested_role,
        ):
            raise PermissionError(
                "You cannot assign this role to this staff member."
            )

        if requested_role not in VALID_ROLES:
            raise ValueError("Invalid staff role.")

        try:
            (
                self.client.table("users")
                .update({"role": requested_role})
                .eq("user_id", target_user_id)
                .execute()
            )
        except Exception as exc:
            raise DataAccessError("Unable to update staff role.") from exc

    def set_staff_status(
        self,
        target_user_id: str,
        is_active: bool,
    ) -> None:
        """Activate or deactivate another staff member."""

        if self.session.role != "admin":
            raise PermissionError("Only administrators can manage staff status.")

        if target_user_id == self.session.user_id:
            raise PermissionError("You cannot deactivate your own account.")

        if not isinstance(is_active, bool):
            raise ValueError("Invalid account status.")

        try:
            (
                self.client.table("users")
                .update({"is_active": is_active})
                .eq("user_id", target_user_id)
                .execute()
            )
        except Exception as exc:
            raise DataAccessError("Unable to update staff status.") from exc
        
    def add_staff(
        self,
        full_name: str,
        email: str,
        password: str,
        role: str,
    ) -> None:
        """Create a Supabase Auth account and its staff profile."""

        if self.session.role != "admin":
            raise PermissionError("Only administrators can add staff.")

        full_name = full_name.strip()
        email = email.strip().lower()

        if not full_name:
            raise ValueError("Full name is required.")

        if not email or "@" not in email:
            raise ValueError("Enter a valid email address.")

        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")

        if role not in VALID_ROLES:
            raise ValueError("Invalid staff role.")

        admin_client = get_supabase_admin_client()
        created_user_id = None

        try:
            response = admin_client.auth.admin.create_user(
                {
                    "email": email,
                    "password": password,
                    "email_confirm": True,
                }
            )

            created_user = response.user

            if created_user is None:
                raise RuntimeError("Supabase did not return a new user.")

            created_user_id = str(created_user.id)

            admin_client.table("users").insert(
                {
                    "user_id": created_user_id,
                    "full_name": full_name,
                    "role": role,
                    "is_active": True,
                }
            ).execute()

        except Exception as exc:
            if created_user_id:
                try:
                    admin_client.auth.admin.delete_user(created_user_id)
                except Exception:
                    pass

            raise DataAccessError(
                 "Unable to create staff account. Check the email and try again."
            ) from exc