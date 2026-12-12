from components.sidebar import get_navigation


def test_admin_navigation_has_every_module():
    navigation = get_navigation("admin")
    assert "Dashboard" in navigation
    assert "User Management" in navigation
    assert "Reports" in navigation


def test_manager_navigation_excludes_user_management():
    navigation = get_navigation("manager")
    assert "Dashboard" in navigation
    assert "Reports" in navigation
    assert "User Management" not in navigation


def test_cashier_navigation_is_restricted():
    navigation = get_navigation("cashier")
    assert navigation == [
        "Dashboard",
        "Products",
        "Customers",
        "Point of Sale",
        "Sales History",
    ]


def test_unknown_role_has_no_navigation():
    assert get_navigation("unknown") == []
