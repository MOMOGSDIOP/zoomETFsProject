from datetime import timedelta

from backend.app.core.security import create_token


PASSWORD = "StrongPassword1"


def register(client, email="investor@example.com"):
    requested = client.post("/auth/request-code", json={"email": email})
    assert requested.status_code == 202
    verified = client.post("/auth/verify-code", json={"email": email, "code": "123456"})
    assert verified.status_code == 200
    verification_token = verified.json()["verificationToken"]
    created = client.post(
        "/auth/set-password",
        json={
            "email": email,
            "password": PASSWORD,
            "verificationToken": verification_token,
        },
    )
    assert created.status_code == 200
    return created.json()["token"]


def test_registration_login_and_protected_identity(client):
    token = register(client)
    identity = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert identity.status_code == 200
    assert identity.json() == {"email": "investor@example.com"}

    login = client.post(
        "/auth/login",
        json={"email": "investor@example.com", "password": PASSWORD},
    )
    assert login.status_code == 200
    assert login.json()["tokenType"] == "bearer"


def test_password_setup_requires_matching_verification_token(client):
    client.post("/auth/request-code", json={"email": "first@example.com"})
    verified = client.post(
        "/auth/verify-code", json={"email": "first@example.com", "code": "123456"}
    ).json()
    response = client.post(
        "/auth/set-password",
        json={
            "email": "second@example.com",
            "password": PASSWORD,
            "verificationToken": verified["verificationToken"],
        },
    )
    assert response.status_code == 401


def test_verification_code_is_single_use(client):
    client.post("/auth/request-code", json={"email": "one-time@example.com"})
    first = client.post(
        "/auth/verify-code", json={"email": "one-time@example.com", "code": "123456"}
    )
    second = client.post(
        "/auth/verify-code", json={"email": "one-time@example.com", "code": "123456"}
    )
    assert first.status_code == 200
    assert second.status_code == 401


def test_login_rate_limit_is_shared_in_cache(client):
    register(client, "limited@example.com")
    for _ in range(3):
        response = client.post(
            "/auth/login", json={"email": "limited@example.com", "password": "wrong"}
        )
        assert response.status_code == 401
    blocked = client.post(
        "/auth/login", json={"email": "limited@example.com", "password": PASSWORD}
    )
    assert blocked.status_code == 429


def test_expired_access_token_is_rejected(client):
    token = create_token("expired@example.com", "access", timedelta(seconds=-1))
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_password_policy_is_enforced(client):
    response = client.post(
        "/auth/set-password",
        json={
            "email": "weak@example.com",
            "password": "weak",
            "verificationToken": "bad",
        },
    )
    assert response.status_code == 422
