# Login

## High Level Definitions
- **REQ-02** A registered user shall be able to authenticate a session.

## Low Level Definitions
- **REQ-00.1** The system shall validate incoming request payloads against the schema defined for the corresponding endpoint.
- **REQ-00.2** The system shall reject requests containing payloads that do not conform to the corresponding schema.
- **REQ-00.3** The system shall return an appropriate client error response when request payload validation fails.
- **REQ-02** A registered user shall be able to authenticate a session.
- **REQ-02.1** The system shall authenticate a user when the submitted username and password match the credentials of an existing account.
- **REQ-02.2** The system shall reject authentication attempts when the submitted username and password do not match an existing account.
- **REQ-02.3** The system shall redirect users to their profile page following successful authentication.
- **REQ-02.4** The system shall limit login attempts from a source IP address to five attempts within a rolling 60-second window.

## Diagrams
- None

## Use Case

| **Use Case ID:** | UC-02 |  |  |
| :--- | :--- | :--- | :--- |
| **Use Case Name:** | Log In |  |  |
| **Created By:** | Owen Brown | **Last Updated By:** | Owen Brown |
| **Date Created:** | 2026-11-28 | **Last Updated Date:** | 2026-11-28 |
| **Description:** | A registered user submits a username and password to authenticate. The system validates the request and, when the credentials are valid, establishes an authenticated session and redirects the user to their profile page. |  |  |
| **Actors:**<br>Primary<br>Secondary | Registered User<br>— |  |  |
| **Triggers:** | • User submits the log-in form. |  |  |
| **Pre-conditions:** | • User is not currently authenticated. |  |  |
| **Post-Conditions:** | • User is authenticated and viewing their profile page.<br>• A successful login attempt is recorded for audit purposes. |  |  |
| **Normal Flow:** | 1. User opens the log-in page.<br>2. System presents the log-in form.<br>3. User submits a username and a password.<br>4. System validates the submitted payload against the authentication schema (REQ-00.1).<br>5. System checks whether the source IP address is permitted to make another login attempt (REQ-02.4).<br>6. System looks up the account and verifies the submitted credentials (REQ-02.1).<br>7. System records the login attempt as successful for audit purposes.<br>8. System clears prior session state and establishes an authenticated session.<br>9. System redirects the user to their profile page (REQ-02.3). |  |  |
| **Alternate Flows:** | — |  |  |
| **Exceptions:** | **4E · Submitted payload does not conform to the authentication schema**<br>Branches from Step 4 → Rejoins at Step 3<br>1. System rejects the request before credential verification or login-attempt accounting executes (REQ-00.2).<br>2. System returns a 400 Bad Request response with an appropriate validation error message (REQ-00.3).<br>*Postcondition:* No authentication occurs and no login attempt is recorded.<br><br>**5E · Source IP has exceeded the login rate limit**<br>Branches from Step 5 → Rejoins at Step 3<br>1. System refuses the authentication attempt.<br>2. System returns a 429 Too Many Requests response with an appropriate rate-limit message.<br>3. User waits until the rate-limit window permits another attempt and resubmits the form.<br>*Postcondition:* No authentication occurs.<br><br>**6E · Submitted credentials do not match an existing account**<br>Branches from Step 6 → Rejoins at Step 3<br>1. System rejects the attempt with the generic message Invalid username or password, avoiding disclosure of whether the username exists (REQ-02.2).<br>2. System records the login attempt as failed for audit purposes.<br>3. User re-enters their credentials.<br>*Postcondition:* No authenticated session is created and the failed login attempt is recorded (REQ-02.2). |  |  |
| **Includes:** | — |  |  |
| **Extends:** | — |  |  |
| **Priority:** | High |  |  |
| **Special Conditions:** | • Login attempts are limited to five attempts per source IP in a rolling 60-second window (REQ-02.4).<br>• Failed and successful login attempts are recorded with username and source IP for audit purposes.<br>• Username must be 3-20 characters matching [A-Za-z0-9_]; password must be 8-128 characters.<br>• A new authenticated session is established after clearing prior session state. |  |  |
| **Assumptions:** | • A username maps to at most one account. |  |  |
| **Notes and Issues:** | • A generic failure message avoids disclosing whether the username exists.<br>• Clarify whether the login rate limit counts all attempts or only failed attempts. |  |  |

## Tests

| Test ID | Description | Requirement | Automated test |
| :--- | :--- | :--- | :--- |
| `CT-LOGI-00.2-01` | Login endpoint rejects a payload that does not conform to the schema (invalid username and password formats) and returns a 400 response with the login form and an error message. | REQ-00.1–00.3 | `test_CT_LOGI_00_2_01` |
| `CT-LOGI-00.2-02` | Login endpoint rejects an empty payload (all required fields missing) and returns a 400 response with the login form and an error message. | REQ-00.2, REQ-00.3 | `test_CT_LOGI_00_2_02` |
| `CT-LOGI-02.1-01` | Login endpoint authenticates a session when the submitted username and password match an existing account, starts an authenticated session and returns a 302 redirect to the profile page. | REQ-02.1, REQ-02.3 | `test_CT_LOGI_02_1_01` |
| `CT-LOGI-02.2-01` | System rejects login with a username that does not match an existing account and returns the login page with a 401 response and the generic error message. | REQ-02.2 | `test_CT_LOGI_02_2_01` |
| `CT-LOGI-02.2-02` | System rejects login with the correct username but an incorrect password and returns the login page with a 401 response and the generic error message. | REQ-02.2 | `test_CT_LOGI_02_2_02` |
| `CT-LOGI-02.4-01` | A single source IP cannot make more than five account login attempts within a configure rolling window time. Subsequent requests reload the signup page with a 429 response. | REQ-02.4 | `test_CT_LOGI_02_4_01` |

## Code Considerations:
- /templates
  - `login.html`
    - `displays`:
      - `error` message
    - `submits`:
      - `username`
      - `password`
      - `csrf_token`
- /models
  - `User` (user_model.py)
    - `id`
    - `username`
    - `password`
  - `LoginAttempt` (login_attempt_model.py)
    - `id`
    - `ip_address`
    - `username`
    - `success`
    - `timestamp`
- /repositories
  - `users_repository`
    - `.get_by_username(db, username) -> User | None`
  - `login_attempts_repository`
    - `.write_attempt(db, attempt) -> LoginAttempt`
      - `Note:` add only; the service owns the commit.
- /services
  - `AuthService` (auth_service.py)
    - `Uses user_dao, login_dao`
    - `DUMMY_PASSWORD_HASH`
      - `Note:` verified when the username does not exist, so both failure paths cost the same time.
    - `AuthStatus`
      - `SUCCESS`
      - `INVALID_CREDENTIALS`
    - `AuthResult`
      - `status: AuthStatus`
      - `user_id: int | None`
    - `.authenticate(db, username, password, *, ip_address, timestamp) -> AuthResult`
      - `Note:` writes the attempt and commits before returning.
- /decorators.py
  - `LoginPayloadFilter`
    - `username: 3-20 chars, [a-zA-Z0-9_]`, lowercased before the controller
    - `password: 15-128`
  - `request_filter(model, "form")`
    - validates the payload, drops `csrf_token`, re-renders with 400 on failure
  - `rate_limiter("login")`
    - five attempts per IP per 60 seconds, 429 when exhausted
- /password_validator.py
  - `.verify_password(stored_hash, submitted_password) -> bool`
    - `Note:` Argon2id verification; the comparison is constant-time inside the library.
- /session_auth.py
  - `.login_user(user_id)` — `session.clear()` then sets `session["user_id"]`
    - `Note:` clearing the session also rotates the CSRF token.
- /app.py
  - `@bp.get("/login")` → `get_login`
    - renders `login.html`
  - `@bp.post("/login")`
    - `@request_filter(LoginPayloadFilter, "form")`
    - `@rate_limiter("login")`
    - `post_login(payload)`
      - supplies `ip_address` and a UTC `timestamp` to the service
      - `SUCCESS` → `login_user`, 302 to the profile
      - `INVALID_CREDENTIALS` → 401, form re-rendered with the generic message
  - `create_app` wiring for `session_factory`, `rate_limiters["login"]`, `login_dao`, `auth_service`
