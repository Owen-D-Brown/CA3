from playwright.sync_api import expect
def test_PW_REG_UC1_SUCCESS_01(page, pw_server):
    # instanc eusername email password
    username = "pw_success_user"
    email = "pw_success@example.com"
    password = "SecurePassword123"


    # go to signup, fill the forms, click the button
    page.goto(f"{pw_server}/signup")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign up").click()

    # confirm /profile redirect, confirm fields match,
    expect(page).to_have_url(f"{pw_server}/profile")
    expect(page.get_by_role("heading", name=f"Welcome, {username}")).to_be_visible()
    expect(page.get_by_role("button", name="Logout")).to_be_visible()

# Confirm front end filter doesn't allow POST requests on all three form fields.
def test_PW_REG_UC1_3E_01(page, pw_server):
    cases = {
        "Username": "ab",
        "Email": "not-an-email",
        "Password": "short",
    }
    posts = []
    page.on("request", lambda request: posts.append(request) if request.method == "POST" else None)

    for field, invalid_value in cases.items():
        posts.clear()
        page.goto(f"{pw_server}/signup")

        page.get_by_label("Username").fill("pw_valid_user")
        page.get_by_label("Email").fill("pw_valid@example.com")
        page.get_by_label("Password").fill("SecurePassword123")
        page.get_by_label(field).fill(invalid_value)
        page.get_by_role("button", name="Sign up").click()

        expect(page).to_have_url(f"{pw_server}/signup")
        assert page.get_by_label(field).evaluate("tag => tag.matches(':user-invalid')") is True, field
        assert posts == []

# Confirm that the schema payload validator returns correctly if the front-end validation is bypassed.
def test_PW_REG_UC1_4E_01(page, pw_server):
    page.goto(f"{pw_server}/signup")

    posts = []
    page.on("request", lambda request: posts.append(request) if request.method == "POST" else None)

    # Turn off form validation to let the request go through
    page.locator("form").evaluate("form => form.noValidate = true")
    page.get_by_label("Username").fill("ab")
    page.get_by_label("Email").fill("pw_valid@example.com")
    page.get_by_label("Password").fill("SecurePassword123")
    page.get_by_role("button", name="Sign up").click()

    assert len(posts) == 1
    expect(page).to_have_url(f"{pw_server}/signup")
    expect(page.get_by_role("heading", name="Create Account")).to_be_visible()
    expect(page.get_by_text("Invalid username, email or password entry.")).to_be_visible()

def test_PW_REG_UC1_5E_01(page, pw_server, seeded_user):
    # We use seeded user to pass schema validation for sure and ensure no new users created.
    # Rate limiting applies for all requests, success and failure, AFTER schema validation has cleared.
    for n in range(1, 6):
        page.goto(f"{pw_server}/signup")
        page.get_by_label("Username").fill(f"pw_dup_{n}")
        page.get_by_label("Email").fill(seeded_user["email"])
        page.get_by_label("Password").fill("SecurePassword123")
        page.get_by_role("button", name="Sign up").click()

        expect(page.get_by_text("Registration could not be completed")).to_be_visible()

    page.goto(f"{pw_server}/signup")
    page.get_by_label("Username").fill("pw_dup_6")
    page.get_by_label("Email").fill(seeded_user["email"])
    page.get_by_label("Password").fill("SecurePassword123")
    page.get_by_role("button", name="Sign up").click()

    expect(page.get_by_text("You are rate limited please try again later.")).to_be_visible()

def test_PW_REG_UC1_6E_01(page, pw_server, seeded_user):
    page.goto(f"{pw_server}/signup")

    page.get_by_label("Username").fill("pw_dup_email")
    page.get_by_label("Email").fill(seeded_user["email"])
    page.get_by_label("Password").fill("SecurePassword123")
    page.get_by_role("button", name="Sign up").click()

    # Duplicate Email check.
    expect(page).to_have_url(f"{pw_server}/signup")
    expect(page.get_by_text("Registration could not be completed")).to_be_visible()

    page.goto(f"{pw_server}/signup")

    page.get_by_label("Username").fill(seeded_user["username"])
    page.get_by_label("Email").fill("pw_dup_username@example.com")
    page.get_by_label("Password").fill("SecurePassword123")
    page.get_by_role("button", name="Sign up").click()

    # Duplicate Username check.
    expect(page).to_have_url(f"{pw_server}/signup")
    expect(page.get_by_text("Registration could not be completed")).to_be_visible()