# Registration Test Cases

Test case IDs follow `CT-REG-<REQ clause>-<nn>`, where the middle segment is the
requirement clause that the case verifies. Automated tests use the same ID with
dots and hyphens replaced by underscores, e.g. `CT-REG-01.3-01` →
`test_CT_REG_01_3_01`.

| Test ID | Description | Requirement | Automated test |
|---|---|---|---|
| `CT-REG-00.2-01` | Registration endpoint rejects a payload that does not conform to the schema (invalid username, email and password formats) and returns a 400 response with the signup form and an error message. | REQ-00.1–00.3, REQ-01.2 | `test_CT_REG_00_2_01` |
| `CT-REG-00.2-02` | Registration endpoint rejects an empty payload (all required fields missing) and returns a 400 response with the signup form and an error message. | REQ-00.2, REQ-00.3, REQ-01.2 | `test_CT_REG_00_2_02` |
| `CT-REG-01.1-01` | System creates exactly one account containing the submitted username and email, stores an Argon2id password hash rather than plaintext, starts an authenticated session and returns a 302 redirect to the profile page. | REQ-01.1, REQ-01.6 | `test_CT_REG_01_1_01` |
| `CT-REG-01.3-01` | System rejects registration using an existing email address and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.3 | `test_CT_REG_01_3_01` |
| `CT-REG-01.4-01` | System rejects registration using an existing username and returns the signup form with a neutral message that does not confirm the identifier is registered. | REQ-01.4 | `test_CT_REG_01_4_01` |
| `CT-REG-01.5-01` | System permits the first five schema-valid registration attempts from a source IP address within the rolling 300-second window. | REQ-01.5 | `test_CT_REG_01_5_01` |
| `CT-REG-01.5-02` | System rejects the sixth schema-valid registration attempt from the same source IP address within the rolling window and returns a 429 response. | REQ-01.5 | `test_CT_REG_01_5_02` |
| `CT-REG-01.5-03` | System permits further registration attempts once the rolling window allows them. | REQ-01.5 | `test_CT_REG_01_5_03` |
| `CT-REG-01.5-04` | A payload rejected by schema validation does not count towards the rate limit. | REQ-01.5, exception 4E | `test_CT_REG_01_5_04` |
| `CT-REG-01.5-05` | System enforces the rate limit independently per source IP address: an exhausted allowance for one address does not block another. | REQ-01.5 | `test_CT_REG_01_5_05` |

CT-LOGI-00.2-01 same as
CT-LOGI-00.2-02 same as
CT-LOGI-02.1-01 Login endpoint permits authentication of a session for a login with username and password combo of existing user, and returns their profile and an authenticated session
CT-LOGI-02.2-01 system rejects login with incorrect username and returns the login page with a generic error message and appropriate error code
CT-LOGI-02.2-02 system rejects login with incorrect password and returns the login page with a generic error message and correct error code
## Coverage

| Requirement | Test cases |
|---|---|
| REQ-00.1–00.3 | `CT-REG-00.2-01`, `CT-REG-00.2-02` |
| REQ-01.1 | `CT-REG-01.1-01` |
| REQ-01.2 | `CT-REG-00.2-01`, `CT-REG-00.2-02` |
| REQ-01.3 | `CT-REG-01.3-01` |
| REQ-01.4 | `CT-REG-01.4-01` |
| REQ-01.5 | `CT-REG-01.5-01`–`CT-REG-01.5-05` |
| REQ-01.6 | `CT-REG-01.1-01` |
