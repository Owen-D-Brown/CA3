
# System terminates the authenticated session and redirects to the home page.
def test_CT_LOGO_03_1_01(client, db, make_user):
    username = "testuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert response.status_code == 302

    response = client.post("/signout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as session:
        assert session.get("user_id") is None


def test_CT_LOGO_03_1_02(client, db, make_user):
    response = client.post("/signout", data={})
    assert response.status_code == 302

    assert response.headers["Location"] == "/"

    with client.session_transaction() as session:
        assert session.get("user_id") is None

# After logout profile page is no longer accessible.
def test_CT_LOGO_03_2_01(client, db, make_user):
    username = "testuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert response.status_code == 302

    response = client.post("/signout")
    assert response.status_code == 302

    profile = client.get("/profile")

    assert profile.status_code == 302
    assert profile.headers["Location"] == "/login"

