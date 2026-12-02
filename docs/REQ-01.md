# Register Account

## High Level Definitions
- **REQ-01** A user shall be able to create an account.

## Low Level Definitions
- **REQ-00.1** The system shall validate incoming request payloads against the schema defined for the corresponding endpoint.
- **REQ-00.2** The system shall reject requests containing payloads that do not conform to the corresponding schema.
- **REQ-00.3** The system shall return an appropriate client error response when request payload validation fails.
- **REQ-01.1** The system shall create an account when all submitted registration details are valid.
- **REQ-01.2** The system shall store account passwords as a memory-hard one-way hash (Argon2id) and shall never store or log the plaintext password.
- **REQ-01.3** The system shall reject registration using an email address already associated with an account.
- **REQ-01.4** The system shall reject registration using a username already associated with an account.
- **REQ-01.5** The system shall prevent further registration attempts from a source IP address after five registration attempts within a rolling 300-second window.
- **REQ-01.6** The system shall automatically authenticate newly registered users and redirect them to their profile page following successful account creation.
- **REQ-01.7** The signup form shall apply native client-side constraint validation and mark invalid fields after the visitor interacts with them, before submission.
- **REQ-01.8** The system shall reject registration when the submitted password appears in the common-password blocklist.

## Diagrams
- None

## Use Case

| **Use Case ID:** | UC-01 |  |  |
| :--- | :--- | :--- | :--- |
| **Use Case Name:** | Register Account |  |  |
| **Created By:** | Owen Brown | **Last Updated By:** | Owen Brown |
| **Date Created:** | 2026-11-28 | **Last Updated Date:** | 2026-11-28 |
| **Description:** | A visitor creates an account using a unique username, email address and password. The system validates the submitted details, creates the account and automatically authenticates the newly registered user. |  |  |
| **Actors:**<br>Primary<br>Secondary | Visitor<br>— |  |  |
| **Triggers:** | • Visitor submits the registration form. |  |  |
| **Pre-conditions:** | • Visitor is not authenticated. |  |  |
| **Post-Conditions:** | • A new account exists with a unique username and email address.<br>• Visitor is authenticated and viewing their profile page. |  |  |
| **Normal Flow:** | 1. Visitor opens the sign-up page.<br>2. System presents the registration form.<br>3. Visitor submits a username, an email address and a password.<br>4. System validates the submitted payload against the registration schema and requirements (REQ-00.1).<br>5. System checks whether the source IP address is permitted to make another registration attempt (REQ-01.5).<br>6. System confirms that the username and email address are not already associated with an account (REQ-01.3, REQ-01.4).<br>7. System securely stores the user's password and creates the account (REQ-01.1, REQ-01.2).<br>8. System establishes an authenticated session for the new account (REQ-01.6).<br>9. System redirects the newly registered user to their profile page (REQ-01.6). |  |  |
| **Alternate Flows:** | — |  |  |
| **Exceptions:** | **4E · Submitted payload does not conform to the registration schema or required fields are missing**<br>Branches from Step 4 → Rejoins at Step 3<br>1. System rejects the request before registration logic or rate-limit accounting executes (REQ-00.2).<br>2. System returns a 400 Bad Request response (REQ-00.3).<br>*Postcondition:* No account is created and no registration attempt is counted towards the rate limit.<br><br>**5E · Source IP has exceeded five registration attempts within the rolling 300-second window**<br>Branches from Step 5 → Rejoins at Step 3<br>1. System refuses the registration attempt.<br>2. System returns a 429 Too Many Requests code and displays an appropriate message.<br>3. Visitor waits until the rate-limit window permits another attempt and resubmits the form.<br>*Postcondition:* No account is created.<br><br>**6E · Email address is already associated with an account**<br>Branches from Step 6 → Rejoins at Step 3<br>1. System rejects the registration attempt (REQ-01.3).<br>2. System displays a neutral message that does not confirm whether the username or email address is registered.<br>3. Visitor enters a different email address.<br>*Postcondition:* No new account is created and the existing account is unchanged.<br><br>**6E2 · Username is already associated with an account**<br>Branches from Step 6 → Rejoins at Step 3<br>1. System rejects the registration attempt (REQ-01.4).<br>2. System displays a neutral message that does not confirm whether the username or email address is registered.<br>3. Visitor enters a different username.<br>*Postcondition:* No new account is created and the existing account is unchanged.<br><br>**3E · A field fails client-side validation**<br>Branches from Step 3 → Rejoins at Step 3<br>1. System applies the signup form’s native constraint validation (REQ-01.7)<br>2. System marks the invalid field after the visitor interacts with it.<br>3. If the visitor submits while a field is invalid, the page button does not let the user send the request.<br>4. Visitor corrects the field(s) and continues.<br>*Postcondition:* No invalid request is sent<br>*Postcondition:* no account is created<br>*Postcondition:* and no registration attempt is counted towards the rate limit.<br><br>**4E2 · Password is present in the common-password blocklist**<br>Branches from Step 4 → Rejoins at Step 3<br>1. System checks the submitted password against the common-password blocklist (REQ-01.8).<br>2. System rejects the registration with a 400 response and an appropriate error message.<br>3. Visitor enters a different password.<br>*Postcondition:* No account is created. |  |  |
| **Includes:** | — |  |  |
| **Extends:** | — |  |  |
| **Priority:** | High |  |  |
| **Special Conditions:** | • Registration attempts are limited to five attempts per source IP in a rolling 300-second window (REQ-01.5).<br>• Username must be 3-20 characters matching [A-Za-z0-9_].<br>• password must be 15-128 characters, email address must be valid.<br>• Request payload validation occurs before rate-limit accounting and registration logic. |  |  |
| **Assumptions:** | • Usernames and email addresses are unique across all accounts. |  |  |
| **Notes and Issues:** | • Email ownership verification is not implemented in the current build.<br>• Passwords must be stored securely. The selected password-hashing algorithm is documented in the technical design.<br>• Registration does not disclose which identifier is in use: a duplicate username and a duplicate email return the same neutral message and the response never states that the account exists. This limits account enumeration but a determined attacker could still correlate the re-rendered form with account existence so full mitigation requires email ownership verification.<br>• Unexpected data integrity errors return a HTTP 500. Concurrency should not be an issue with a single-threaded application. |  |  |

## Tests

| Test ID | Description | Requirement | Automated test |
| :--- | :--- | :--- | :--- |
| `CT-REG-00.2-01` | Registration endpoint rejects a payload that does not conform to the schema (invalid username, email and password formats) and returns a 400 response with the signup form and an error message. | REQ-00.1-REQ-00.3 | `test_CT_REG_00_2_01` |
| `CT-REG-00.2-02` | Registration endpoint rejects an empty payload (all required fields missing) and returns a 400 response with the signup form and an error message. | REQ-00.2, REQ-00.3 | `test_CT_REG_00_2_02` |
| `CT-REG-01.1-01` | System creates exactly one account containing the submitted username and email, stores an Argon2id password hash rather than plaintext, starts an authenticated session and returns a 302 redirect to the profile page. | REQ-01.1, REQ-01.2 | `test_CT_REG_01_1_01` |
| `CT-REG-01.3-01` | System rejects registration using an existing email and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.3 | `test_CT_REG_01_3_01` |
| `CT-REG-01.4-01` | System rejects registration using an existing username and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.4 | `test_CT_REG_01_4_01` |
| `CT-REG-01.5-01` | System permits the first five schema-valid registration attempts from a source IP address within the rolling 300-second window. | REQ-01.5 | `test_CT_REG_01_5_01` |
| `CT-REG-01.5-02` | System rejects the sixth schema-valid registration attempt from the same source IP address within the rolling window and returns a 429 response. | REQ-01.5 | `test_CT_REG_01_5_02` |
| `CT-REG-01.5-03` | System permits further registration attempts once the rolling window allows them. | REQ-01.5 | `test_CT_REG_01_5_03` |
| `CT-REG-01.5-04` | A payload rejected by schema validation does not count towards the rate limit. | REQ-01.5 | `test_CT_REG_01_5_04` |
| `CT-REG-01.5-05` | System enforces the rate limit independently per source IP address: an exhausted allowance for one address does not block another. | REQ-01.5 | `test_CT_REG_01_5_05` |
| `CT-REG-01.8-01` | System rejects registration when the submitted password is present in the common-password blocklist, returns the same generic validation message as a schema failure, and creates no account. | REQ-01.8 | `test_CT_REG_01_8_01` |
| `PW-REG-UC1-SUCCESS-01` | An unauthenticated user can successfully create an account and land on their profile page. | REQ-01.1, REQ-01.6 | `test_PW_REG_UC1_SUCCESS_01` |
| `PW-REG-UC1-3E-01` | The signup form applies native browser validation: an invalid username, email address or password is marked after the visitor interacts with the field, and submission is blocked before any request is sent to the server. | REQ-01.7 | `test_PW_REG_UC1_3E_01` |
| `PW-REG-UC1-4E-01` | A user will have account creation attempts with malformed payloads denied, reloading the signup page with the appropriate error message. | REQ-00.1-REQ-00.3 | `test_PW_REG_UC1_4E_01` |
| `PW-REG-UC1-5E-01` | A single source IP cannot make more than five account creation attempts within a configure rolling window time. Subsequent requests reload the signup page with a 429 response. | REQ-01.5 | `test_PW_REG_UC1_5E_01` |
| `PW-REG-UC1-6E-01` | The system shall reject account creation attempts with email or username submissions already associated with an account. The request should reload the signup page with a 200 response and a neutral message. | REQ-01.3, REQ-01.4 | `test_PW_REG_UC1_6E_01` |

## Code Considerations:
- /templates
  - `signup.html`
    - `displays`:
      - `error` message
    - `interactables`:
      - `button`
        - `text`: "Sign Up"
        - `action`:
          - `posts form to /signup`:
            - `username`
            - `email`
            - `password`
            - `csrf_token`
      - `link`
        - `get /login`
- /models
  - `User` (user_model.py)
    - `id`
    - `username`
    - `email`
    - `password`
    - `is_public`
  - `Note:` `password` holds the Argon2id hash
- /repositories
  - `users_repository`
    - `.get_by_username(session, username) -> User | None`
    - `.get_by_email(session, email) -> User | None`
    - `.create_user(session, user) -> User`
- /services
  - `AuthService` (auth_service.py)
    - `Uses user_dao`
    - `RegisterStatus ENUM`
      - `CREATED`
      - `DUPLICATE`
      - `DB_ERROR`
    - `RegisterResult`
      - `status: RegisterStatus`
      - `user_id: int | None`
    - `.register_user(db, username, email, password) -> RegisterResult`
- /decorators.py
  - `SignupPayloadFilter`
    - `username: 3-20 chars, [a-zA-Z0-9_]`, lowercased before the controller
    - `password: 15-128`
    - `email: EmailStr, max 254`
  - `request_filter(model, "form")`
    - validates the payload, drops `csrf_token`, re-renders with 400 on failure
  - `rate_limiter("signup")`
    - five attempts per IP per 300 seconds, 429 when exhausted
- /password_validator.py
  - `.hash_password(password) -> str`
    - `Note:` Argon2id, time_cost=2, memory_cost=19*1024, parallelism=1.
- /session_auth.py
  - `.login_user(user_id)` — `session.clear()` then sets `session["user_id"]`
- /app.py
  - `@bp.get("/signup")` → `get_signup`
    - renders `signup.html`
  - `@bp.post("/signup")`
    - `@request_filter(SignupPayloadFilter, "form")`
    - `@rate_limiter("signup")`
    - `post_signup(payload)`
      - `CREATED` -> `login_user`, 302 to the profile
      - `DUPLICATE` -> 200, form re-rendered with a neutral message
      - `DB_ERROR` -> 500, form re-rendered
  - `create_app` wiring for `session_factory`, `rate_limiters["signup"]`, `user_dao`, `auth_service`
  - -/`password_validator.py`
    - `is_common_password() -> `bool`
    - `common_passwords.txt`
    - COMMON_PASSWORDS = FrozenList[]
