from playwright.sync_api import expect
# Registered user can log into their account.
def test_PW_LOGI_UC2_SUCCESS_01(page, pw_server, seeded_user):
    page.goto(f"{pw_server}/login")
    expect(page.get_by_role("heading", name="Sign In")).to_be_visible()

    page.get_by_label("Username").fill(seeded_user["username"])
    page.get_by_label("Password").fill("ExistingPassword123")
    page.get_by_role("button", name="Log in").click()

    expect(page).to_have_url(f"{pw_server}/profile")
    expect(page.get_by_role("heading", name=f"Welcome, {seeded_user['username']}")).to_be_visible()
    expect(page.get_by_role("button", name="Logout")).to_be_visible()

# Payloads invalid to schema are reject.
def test_PW_LOGI_UC2_4E_01(page, pw_server):
    page.goto(f"{pw_server}/login")

    posts = []
    page.on("response", lambda req: posts.append(req) if req.request.method == "POST" else None)

    # Turn off form validation to let the request reach the server.
    page.locator("form").evaluate("form => form.noValidate = true")
    page.get_by_label("Username").fill("ab")
    page.get_by_label("Password").fill("short")

    with page.expect_navigation() as navigation:
        page.get_by_role("button", name="Log in").click()

    assert navigation.value.status == 400
    assert len(posts) == 1
    expect(page).to_have_url(f"{pw_server}/login")
    expect(page.get_by_role("heading", name="Sign In")).to_be_visible()
    expect(page.get_by_text("Invalid username or password format.")).to_be_visible()


# No more than 5 requests before rate limiting.
def test_PW_LOGI_UC2_5E_01(page, pw_server, seeded_user):
    for _ in range(5):
        page.goto(f"{pw_server}/login")
        page.get_by_label("Username").fill(seeded_user["username"])
        page.get_by_label("Password").fill("WrongPassword12345")

        with page.expect_navigation() as navigation:
            page.get_by_role("button", name="Log in").click()

        assert navigation.value.status == 401
        expect(page.get_by_text("Invalid username or password", exact=True)).to_be_visible()

    page.goto(f"{pw_server}/login")
    page.get_by_label("Username").fill(seeded_user["username"])
    page.get_by_label("Password").fill("ExistingPassword123")

    with page.expect_navigation() as navigation:
        page.get_by_role("button", name="Log in").click()

    assert navigation.value.status == 429
    expect(page.get_by_text("Too many login attempts.")).to_be_visible()

# Unknown username and passwords return the same message.
def test_PW_LOGI_UC2_6E_01(page, pw_server, seeded_user):
    messages = []

    for username, password in (("no_correct_user", "ExistingPassword123"), (seeded_user["username"], "IncorrectPassword123")):
        page.goto(f"{pw_server}/login")
        page.get_by_label("Username").fill(username)
        page.get_by_label("Password").fill(password)

        with page.expect_navigation() as navigation:
            page.get_by_role("button", name="Log in").click()

        assert navigation.value.status == 401
        expect(page.get_by_text("Invalid username or password", exact=True)).to_be_visible()
        messages.append(page.get_by_text("Invalid username or password", exact=True).inner_text())

    # The message must not reveal whether the username exists.
    assert messages[0] == messages[1]
    expect(page).to_have_url(f"{pw_server}/login")