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
| **Normal Flow:** | 1. Visitor opens the sign-up page.<br>2. System presents the registration form.<br>3. Visitor submits a username, an email address and a password.<br>4. System validates the submitted payload against the registration schema and requirements (REQ-00.1).<br>5. System checks whether the source IP address is permitted to make another registration attempt (REQ-01.5).<br>6. System confirms that the username and email address are not already associated with an account (REQ-01.3, REQ-01.4).<br>7. System securely stores the user's password and creates the account (REQ-01.1).<br>8. System establishes an authenticated session for the new account (REQ-01.6).<br>9. System redirects the newly registered user to their profile page (REQ-01.6). |  |  |
| **Alternate Flows:** | — |  |  |
| **Exceptions:** | **4E · Submitted payload does not conform to the registration schema or required fields are missing**<br>Branches from Step 4 → Rejoins at Step 3<br>1. System rejects the request before registration logic or rate-limit accounting executes (REQ-00.2).<br>2. System returns a 400 Bad Request response (REQ-00.3).<br>*Postcondition:* No account is created and no registration attempt is counted towards the rate limit.<br><br>**5E · Source IP has exceeded five registration attempts within the rolling 300-second window**<br>Branches from Step 5 → Rejoins at Step 3<br>1. System refuses the registration attempt.<br>2. System returns a 429 Too Many Requests response and displays a rate-limit message.<br>3. Visitor waits until the rate-limit window permits another attempt and resubmits the form.<br>*Postcondition:* No account is created.<br><br>**6E · Email address is already associated with an account**<br>Branches from Step 6 → Rejoins at Step 3<br>1. System rejects the registration attempt (REQ-01.3).<br>2. System displays a neutral error message that does not confirm whether the username or email address is already registered.<br>3. Visitor enters a different email address.<br>*Postcondition:* No new account is created and the existing account is unchanged.<br><br>**6E2 · Username is already associated with an account**<br>Branches from Step 6 → Rejoins at Step 3<br>1. System rejects the registration attempt (REQ-01.4).<br>2. System displays a neutral error message that does not confirm whether the username or email address is already registered.<br>3. Visitor enters a different username.<br>*Postcondition:* No new account is created and the existing account is unchanged. |  |  |
| **Includes:** | — |  |  |
| **Extends:** | — |  |  |
| **Priority:** | High |  |  |
| **Special Conditions:** | • Registration attempts are limited to five attempts per source IP in a rolling 300-second window (REQ-01.5).<br>• Username must be 3-20 characters matching [A-Za-z0-9_]; password must be 15-128 characters; email address must be valid.<br>• Request payload validation occurs before rate-limit accounting and registration logic. |  |  |
| **Assumptions:** | • Usernames and email addresses are unique across all accounts. |  |  |
| **Notes and Issues:** | • Email ownership verification is not implemented in the current build.<br>• Passwords must be stored securely; the selected password-hashing algorithm is documented in the technical design.<br>• Registration does not disclose which identifier is in use: a duplicate username and a duplicate email return the same neutral message, and the response never states that the account exists. This limits account enumeration, but a determined attacker could still correlate the re-rendered form with account existence, so full mitigation requires email ownership verification.<br>• Unexpected persistence failures return HTTP 500. |  |  |

---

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
| **Special Conditions:** | • Login attempts are limited to five attempts per source IP in a rolling 60-second window (REQ-02.4).<br>• Failed and successful login attempts are recorded with username and source IP for audit purposes.<br>• Username must be 3-20 characters matching [A-Za-z0-9_]; password must be 15-128 characters.<br>• A new authenticated session is established after clearing prior session state. |  |  |
| **Assumptions:** | • A username maps to at most one account. |  |  |
| **Notes and Issues:** | • A generic failure message avoids disclosing whether the username exists.<br>• The login rate limit counts all schema-valid attempts, successful and failed. Payloads rejected by schema validation do not count, because validation runs before rate-limit accounting. |  |  |

---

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
