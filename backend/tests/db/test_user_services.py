from backend.app.services.user_service import (
    create_user,
    get_user_by_email,
    update_user_password,
)


def test_user_service_normalizes_email_and_updates_password(db_session):
    user = create_user(db_session, "Investor@Example.COM", "hash-one")
    assert user.email == "investor@example.com"
    assert get_user_by_email(db_session, "INVESTOR@example.com").id == user.id
    updated = update_user_password(db_session, user.email, "hash-two")
    assert updated.hashed_password == "hash-two"
