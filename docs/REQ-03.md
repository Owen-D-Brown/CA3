- **REQ-03** An authenticated user shall be able to terminate their session.

## LLDs

- **REQ-03-01** An authenticated user should be able to log out
- **REQ-03-02** Protected pages should no longer be accessible once the session is terminated
- **REQ-03-03** Logout should redirect the user to the home page

## Code Needed:
- /templates
  - `user_profile.html`
    - `submits`:
      - `csrf_token`
      - logout form, POST to `main.post_logout`
- /session_auth.py
  - `.logout_user()` — `session.clear()`
  - `.login_required(func)`
    - redirects to the login page when `session["user_id"]` is absent
      - `Note:` this is what enforces REQ-03-02 for protected routes.
- /app.py
  - `@bp.post("/signout")` → `post_logout`
    - logs `user_id` and source IP
    - `logout_user()`
    - 302 to the landing page
  - `create_app` — `CSRFProtect` and the session cookie config (`HTTPONLY`, `SAMESITE="Lax"`)
    - `Note:` no models, repositories or services are involved; logout only mutates session state.

## Use Case


| **Use Case ID:** | UC-03 |  |  |
| :--- | :--- | :--- | :--- |
| **Use Case Name:** | Log Out |  |  |
| **Created By:** | Owen Brown | **Last Updated By:** | Owen Brown |
| **Date Created:** | 2026-11-28 | **Last Updated Date:** | 2026-11-28 |
| **Description:** | An authenticated user requests to log out. The system terminates the authenticated session and redirects the user to the home page. |  |  |
| **Actors:**<br>Primary<br>Secondary | Registered User<br>— |  |  |
| **Triggers:** | • Authenticated user submits a log-out request. |  |  |
| **Pre-conditions:** | • User has an authenticated session. |  |  |
| **Post-Conditions:** | • The authenticated session is terminated and no longer grants access to authenticated resources.<br>• User is returned to the home page. |  |  |
| **Normal Flow:** | 1. Authenticated user submits a log-out request.<br>2. System records the log-out event for audit purposes.<br>3. System terminates the authenticated session (REQ-03.1).<br>4. System redirects the user to the home page (REQ-03.3). |  |  |
| **Alternate Flows:** | — |  |  |
| **Exceptions:** | **1E · A log-out request is received without an authenticated session**<br>Branches from Step 1 → Use case ends<br>1. System determines that the requester does not have an authenticated session.<br>2. System leaves the requester unauthenticated.<br>3. System redirects the requester to the home page.<br>*Postcondition:* No authenticated session exists.<br>*Postcondition:* No protected resources are made accessible. |  |  |
| **Includes:** | — |  |  |
| **Extends:** | — |  |  |
| **Priority:** | Medium |  |  |
| **Special Conditions:** | • Log-out uses a POST request to avoid changing authentication state through a GET request.<br>• Log-out events are recorded for audit purposes.<br>• The log-out request should be protected against cross-site request forgery (CSRF). |  |  |
| **Assumptions:** | • The session cookie is the only artifact granting authenticated access. |  |  |
| **Notes and Issues:** | • Confirm that the session implementation invalidates or expires the authenticated session as required; clearing a client-side cookie alone may not invalidate a previously copied session cookie. |  |  |


## Tests


| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-LOGO-03.1-01` | Logout endpoint terminates the authenticated session and returns a 302 redirect to the home page. | REQ-03.1, REQ-03.3 | `test_CT_LOGO_03_1_01` |
| `CT-LOGO-03.2-01` | After logout the system no longer grants access to the protected profile page and returns a 302 redirect to the login page. | REQ-03.2 | `test_CT_LOGO_03_2_01` |

