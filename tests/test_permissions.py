import pytest

from auth.permissions import (
    can_assign_role,
    can_manage_staff,
    require_permission,
    role_has_permission,
)


def test_admin_has_full_access():
    assert role_has_permission("admin", "staff.manage")
    assert role_has_permission("admin", "reports.view")


def test_manager_cannot_manage_staff():
    assert not can_manage_staff("manager")
    assert not role_has_permission("manager", "staff.manage")


def test_cashier_cannot_manage_purchases_or_inventory():
    assert not role_has_permission("cashier", "purchases.manage")
    assert not role_has_permission("cashier", "inventory.manage")


def test_all_staff_roles_can_access_dashboard():
    assert role_has_permission("admin", "dashboard.view")
    assert role_has_permission("manager", "dashboard.view")
    assert role_has_permission("cashier", "dashboard.view")


def test_unauthorized_role_is_denied():
    assert not role_has_permission("unknown", "dashboard.view")
    with pytest.raises(PermissionError):
        require_permission("unknown", "dashboard.view")


def test_admin_cannot_change_own_role():
    assert not can_assign_role(
        "admin",
        "00000000-0000-0000-0000-000000000001",
        "00000000-0000-0000-0000-000000000001",
        "manager",
    )


def test_manager_cannot_assign_roles():
    assert not can_assign_role(
        "manager",
        "00000000-0000-0000-0000-000000000001",
        "00000000-0000-0000-0000-000000000002",
        "cashier",
    )
