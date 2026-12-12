from auth.authentication import is_session_expired, should_refresh_session
from auth.authentication import StaffSession


def make_session(expires_at: float) -> StaffSession:
    return StaffSession(
        user_id="00000000-0000-0000-0000-000000000001",
        full_name="Test Staff",
        role="cashier",
        access_token="test-access",
        refresh_token="test-refresh",
        expires_at=expires_at,
    )


def test_expired_session_is_detected():
    assert is_session_expired(make_session(100), now=101)


def test_valid_session_is_not_expired():
    assert not is_session_expired(make_session(200), now=100)


def test_session_nearing_expiry_needs_refresh():
    assert should_refresh_session(make_session(350), now=100)


def test_session_far_from_expiry_does_not_refresh():
    assert not should_refresh_session(make_session(1000), now=100)
