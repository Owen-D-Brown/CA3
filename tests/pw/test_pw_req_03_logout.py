from playwright.sync_api import expect


def test_PW_LOGO_UC3_SUCCESS_01(page, pw_server, seeded_user):
    page.goto(f"{pw_server}/login")
    expect(page.get_by_role("heading", name="Sign In")).to_be_visible()

    page.get_by_label("Username").fill(seeded_user["username"])
    page.get_by_label("Password").fill("ExistingPassword123")
    page.get_by_role("button", name="Log in").click()

    expect(page).to_have_url(f"{pw_server}/profile")

    expect(page.get_by_role("button", name="Logout")).to_be_visible()

    page.get_by_role("button", name="Logout").click()

    expect(page).to_have_url(f"{pw_server}/")
    expect(page.get_by_role("heading", name="Welcome", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Go to Login")).to_be_visible()
    expect(page.get_by_role("button", name="Sign Up")).to_be_visible()

def test_PW_LOGO_UC3_SUCCESS_02(page, pw_server, seeded_user):
    page.goto(f"{pw_server}/login")
    page.get_by_label("Username").fill(seeded_user["username"])
    page.get_by_label("Password").fill("ExistingPassword123")
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url(f"{pw_server}/profile")

    page.get_by_role("button", name="Logout").click()
    expect(page).to_have_url(f"{pw_server}/")

    page.goto(f"{pw_server}/profile")
    expect(page).to_have_url(f"{pw_server}/login")
    expect(page.get_by_role("heading", name="Sign In")).to_be_visible()
