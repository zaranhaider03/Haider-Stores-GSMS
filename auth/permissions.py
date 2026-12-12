"""Central role-permission definitions and backend authorization checks."""

ROLE_PERMISSIONS = {
    "admin": {
        "dashboard.view",
        "staff.manage",
        "staff.view",
        "categories.manage",
        "products.manage",
        "products.view",
        "suppliers.manage",
        "customers.manage",
        "customers.view",
        "purchases.manage",
        "purchases.view",
        "sales.manage",
        "sales.view_all",
        "sales.view_own",
        "inventory.manage",
        "inventory.view",
        "reports.view",
    },
    "manager": {
        "dashboard.view",
        "products.manage",
        "products.view",
        "categories.manage",
        "suppliers.manage",
        "customers.manage",
        "customers.view",
        "purchases.manage",
        "purchases.view",
        "sales.manage",
        "sales.view",
        "sales.view_all",
        "inventory.manage",
        "inventory.view",
        "reports.view",
    },
    "cashier": {
        "dashboard.view",
        "products.view",
        "customers.view",
        "sales.manage",
        "sales.view_own",
        "inventory.view",
    },
}


def normalize_role(role: str | None) -> str | None:
    return role if role in ROLE_PERMISSIONS else None


def role_has_permission(role: str | None, permission: str) -> bool:
    """Return whether a role has permission, with deny-by-default behavior."""

    normalized = normalize_role(role)
    if normalized is None:
        return False
    return permission in ROLE_PERMISSIONS[normalized]


def require_permission(role: str | None, permission: str) -> None:
    """Raise for denied backend operations; the UI must never be the only check."""

    if not role_has_permission(role, permission):
        raise PermissionError(
            f"Role '{role or 'unknown'}' cannot perform '{permission}'."
        )


def can_manage_staff(actor_role: str | None) -> bool:
    return actor_role == "admin"


def can_assign_role(
    actor_role: str | None,
    actor_user_id: str,
    target_user_id: str,
    requested_role: str,
) -> bool:
    """Admin-only role assignment, with an explicit self-role-change block."""

    if actor_role != "admin":
        return False
    if actor_user_id == target_user_id:
        return False
    return requested_role in ROLE_PERMISSIONS
