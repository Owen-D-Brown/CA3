# Derived Test Cases

Test case IDs follow `CT-<AREA>-<REQ clause>-<nn>`, where the middle segment is the
requirement clause that the case verifies. Automated tests use the same ID with
dots and hyphens replaced by underscores, e.g. `CT-REG-01.3-01` →
`test_CT_REG_01_3_01`.

## Registration Test Cases

| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-REG-00.2-01` | Registration endpoint rejects a payload that does not conform to the schema (invalid username, email and password formats) and returns a 400 response with the signup form and an error message. | REQ-00.1–00.3 | `test_CT_REG_00_2_01` |
| `CT-REG-00.2-02` | Registration endpoint rejects an empty payload (all required fields missing) and returns a 400 response with the signup form and an error message. | REQ-00.2, REQ-00.3 | `test_CT_REG_00_2_02` |
| `CT-REG-01.1-01` | System creates exactly one account containing the submitted username and email, stores an Argon2id password hash rather than plaintext, starts an authenticated session and returns a 302 redirect to the profile page. | REQ-01.1, REQ-01.6 | `test_CT_REG_01_1_01` |
| `CT-REG-01.3-01` | System rejects registration using an existing email address and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.3 | `test_CT_REG_01_3_01` |
| `CT-REG-01.4-01` | System rejects registration using an existing username and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.4 | `test_CT_REG_01_4_01` |
| `CT-REG-01.5-01` | System permits the first five schema-valid registration attempts from a source IP address within the rolling 300-second window. | REQ-01.5 | `test_CT_REG_01_5_01` |
| `CT-REG-01.5-02` | System rejects the sixth schema-valid registration attempt from the same source IP address within the rolling window and returns a 429 response. | REQ-01.5 | `test_CT_REG_01_5_02` |
| `CT-REG-01.5-03` | System permits further registration attempts once the rolling window allows them. | REQ-01.5 | `test_CT_REG_01_5_03` |
| `CT-REG-01.5-04` | A payload rejected by schema validation does not count towards the rate limit. | REQ-01.5, exception 4E | `test_CT_REG_01_5_04` |
| `CT-REG-01.5-05` | System enforces the rate limit independently per source IP address: an exhausted allowance for one address does not block another. | REQ-01.5 | `test_CT_REG_01_5_05` |

## Login Test Cases

| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-LOGI-00.2-01` | Login endpoint rejects a payload that does not conform to the schema (invalid username and password formats) and returns a 400 response with the login form and an error message. | REQ-00.1–00.3 | `test_CT_LOGI_00_2_01` |
| `CT-LOGI-00.2-02` | Login endpoint rejects an empty payload (all required fields missing) and returns a 400 response with the login form and an error message. | REQ-00.2, REQ-00.3 | `test_CT_LOGI_00_2_02` |
| `CT-LOGI-02.1-01` | Login endpoint authenticates a session when the submitted username and password match an existing account, records the successful attempt, starts an authenticated session and returns a 302 redirect to the profile page. | REQ-02.1, REQ-02.3 | `test_CT_LOGI_02_1_01` |
| `CT-LOGI-02.2-01` | System rejects login with a username that does not match an existing account and returns the login page with a 401 response and the generic error message. | REQ-02.2 | `test_CT_LOGI_02_2_01` |
| `CT-LOGI-02.2-02` | System rejects login with the correct username but an incorrect password and returns the login page with a 401 response and the generic error message. | REQ-02.2 | `test_CT_LOGI_02_2_02` |

## Logout Test Cases

| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-LOGO-03.1-01` | Logout endpoint terminates the authenticated session and returns a 302 redirect to the home page. | REQ-03.1, REQ-03.3 | `test_CT_LOGO_03_1_01` |
| `CT-LOGO-03.2-01` | After logout the system no longer grants access to the protected profile page and returns a 302 redirect to the login page. | REQ-03.2 | `test_CT_LOGO_03_2_01` |

## CSRF Test Cases

| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-CSRF-00.4-01` | System accepts a state-changing request that includes a valid CSRF token and processes the request normally. | REQ-00.4 | `test_CT_CSRF_00_4_01` |
| `CT-CSRF-00.5-01` | System rejects a state-changing request that includes an invalid CSRF token and returns a 400 response without processing the request. | REQ-00.5 | `test_CT_CSRF_00_5_01` |

## Coverage

| Requirement | Test cases |
|---|---|
| REQ-00.1–00.3 | `CT-REG-00.2-01`, `CT-REG-00.2-02`, `CT-LOGI-00.2-01`, `CT-LOGI-00.2-02` |
| REQ-00.4 | `CT-CSRF-00.4-01` |
| REQ-00.5 | `CT-CSRF-00.5-01` |
| REQ-01.1 | `CT-REG-01.1-01` |
| REQ-01.2 | `CT-REG-01.1-01` |
| REQ-01.3 | `CT-REG-01.3-01` |
| REQ-01.4 | `CT-REG-01.4-01` |
| REQ-01.5 | `CT-REG-01.5-01`–`CT-REG-01.5-05` |
| REQ-01.6 | `CT-REG-01.1-01` |
| REQ-02.1 | `CT-LOGI-02.1-01` |
| REQ-02.2 | `CT-LOGI-02.2-01`, `CT-LOGI-02.2-02` |
| REQ-02.3 | `CT-LOGI-02.1-01` |
| REQ-02.4 | — *(see Known gaps)* |
| REQ-03.1 | `CT-LOGO-03.1-01` |
| REQ-03.2 | `CT-LOGO-03.2-01` |
| REQ-03.3 | `CT-LOGO-03.1-01` |

## Known gaps

Two termination points are implemented in the current build but do not yet have a
derived test case. Both are recorded here rather than silently omitted from the
coverage table.

- **`REQ-02.4` – login rate limiting.** No `CT-LOGI-02.4-*` case exists. The
  registration equivalent is covered by `CT-REG-01.5-01`–`CT-REG-01.5-05`; the
  login limiter (`create_app(login_attempts=5, login_window_seconds=60.0)` and
  `@rate_limiter("login", ...)`) has no CT at all. A test should reuse the
  registration rate-limit shape: fifth attempt accepted, sixth attempt rejected
  with 429, window expiry restores access, and the limit is enforced per source
  IP.
- **`RegisterStatus.DB_ERROR` – persistence failure during registration.** The
  `except SQLAlchemyError` → `db.rollback()` → HTTP 500 branch in
  `AuthService.register_user` and `post_signup` is a termination point in the
  registration LLD with no CT. A test should force
  `UsersRepository.create_user` or `Session.commit` to raise, then assert a 500
  response, a neutral error message, no account row, and a usable session
  afterwards (proving the rollback ran).
