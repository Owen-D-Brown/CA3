# Security Standards

## 1. Scope and conformance target

| ID | Standard | Version | Role in this project |
|---|---|---|---|
| `STD-NIST-63B` | NIST SP 800-63B | 4 (2025) | Authentication, password and authenticator requirements |
| `STD-ASVS` | OWASP Application Security Verification Standard | 5.0.0 (2025) | Application security control baseline |
| `STD-TOP10` | OWASP Top 10 | 2021 | Web application risk mapping |
| `STD-CS` | OWASP Cheat Sheet Series | Current | Implementation guidance for specific controls |
| `STD-800-92` | NIST SP 800-92 | 2006 | Security log management |
| `STD-RFC5425` | RFC 5425 | 2009 | Syslog over TLS transport |
| `STD-SSDF` | NIST SP 800-218 | 1.1 (2022) | Secure software development framework |
| `STD-CWE` | MITRE CWE | Current | Weakness classification |

**Conformance target:** OWASP ASVS 5.0 Level 1, with selected Level 2 controls for authentication, session management, CSRF, secrets and logging. Password handling is assessed against NIST SP 800-63B-4.

**Status legend:** `Yes` = implemented; `Partial` = partially implemented; `No` = not implemented; `N/A` = not applicable or deliberately deferred.

## 2. OWASP ASVS 5.0 control selection

| ASVS chapter | Why selected | HLD area |
|---|---|---|
| V1 Encoding and Sanitization | XSS, SQL injection, template injection | Request handling, rendering |
| V2 Validation and Business Logic | Input validation and business rules | Registration, login |
| V3 Web Frontend Security | Cookies, CSRF, security headers | Browser/session HLD |
| V6 Authentication | Password and authentication controls | Authentication HLD |
| V7 Session Management | Session lifecycle and termination | Session HLD |
| V8 Authorization | Future profile/team ownership checks | Authorization HLD |
| V12 Secure Communication | HTTPS/TLS | Deployment HLD |
| V13 Configuration | Secrets, debug mode, configuration | Deployment HLD |
| V14 Data Protection | Sensitive data handling | Data HLD |
| V16 Security Logging and Error Handling | Audit and error handling | Logging HLD |

## 3. Username and email standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-USER-01` | Username normalisation | OWASP Authentication Cheat Sheet; ASVS v5.0.0-6.3.8 | Normalise usernames before storage and comparison; treat them case-insensitively | Yes | Pydantic filters normalise usernames to lowercase before storage and lookup. |
| `STD-USER-02` | Username character set | OWASP Input Validation Cheat Sheet; ASVS v5.0.0-2.2.1 | Use a positive allowlist of permitted characters | Yes | `[A-Za-z0-9_]` |
| `STD-USER-03` | Username length | OWASP Authentication Cheat Sheet; ASVS v5.0.0-2.2.1 | Bound username length to prevent abuse and storage issues | Yes | 3–20 characters |
| `STD-USER-04` | Username uniqueness | OWASP Authentication Cheat Sheet | Usernames must be unique within the application | Yes | Database uniqueness plus lowercase normalisation makes application-level uniqueness case-insensitive. Existing mixed-case rows would require a data migration. |
| `STD-USER-05` | Account enumeration | OWASP Authentication Cheat Sheet; ASVS v5.0.0-6.3.8 | Do not reveal whether a username or email exists | Yes | Duplicate registration uses one neutral message; login uses one generic failure message. |
| `STD-EMAIL-01` | Email format | RFC 5321/5322; OWASP Input Validation Cheat Sheet; ASVS v5.0.0-2.2.1 | Validate email syntax and bound length | Yes | Pydantic `EmailStr`, maximum 254 characters |
| `STD-EMAIL-02` | Email uniqueness | OWASP Authentication Cheat Sheet | An email address must not belong to multiple accounts | Yes | Database unique constraint |
| `STD-EMAIL-03` | Email verification | OWASP Authentication Cheat Sheet | Verify ownership before treating email as trusted | No | Not implemented; document as a known limitation. |

## 4. Password standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-PWD-01` | Minimum length | NIST SP 800-63B-4; ASVS v5.0.0-6.2.1 | At least 15 characters for single-factor authentication, or at least 8 with MFA | Yes | Minimum is 15 characters, aligned with NIST single-factor authentication requirements. |
| `STD-PWD-02` | Maximum length | NIST SP 800-63B-4; ASVS v5.0.0-6.2.9 | Allow at least 64 characters | Yes | Maximum 128 characters |
| `STD-PWD-03` | Composition rules | NIST SP 800-63B-4; ASVS v5.0.0-6.2.5 | Do not require upper/lowercase, digit or symbol combinations | Yes | No composition rules |
| `STD-PWD-04` | Character set | NIST SP 800-63B-4 | Accept printing ASCII, spaces and Unicode | Yes | No character restriction in the Pydantic model |
| `STD-PWD-05` | Common/breached password blocklist | NIST SP 800-63B-4; ASVS v5.0.0-6.2.4 and 6.2.12 | Reject common, expected and breached passwords | No | Not implemented. Minimum ASVS L1 baseline would be the top 3000 passwords; NIST calls for breached-password checking. |
| `STD-PWD-06` | Periodic password rotation | NIST SP 800-63B-4; ASVS v5.0.0-6.2.10 | Do not require periodic rotation without evidence of compromise | Yes | No rotation policy |
| `STD-PWD-07` | Password hints and security questions | NIST SP 800-63B-4; ASVS v5.0.0-6.4.2 | Do not use password hints or knowledge-based authentication | Yes | Neither is implemented |
| `STD-PWD-08` | Paste and password managers | NIST SP 800-63B-4; ASVS v5.0.0-6.2.7 | Permit paste, autofill and password-manager use | Yes | No paste blocking |
| `STD-PWD-09` | Password modification | ASVS v5.0.0-6.2.2 and 6.2.3 | Allow password change and require the current password | No | Password-change feature not implemented |
| `STD-PWD-10` | MFA | ASVS v5.0.0-6.3.3 | Use MFA or an equivalent combination of authentication factors | No | Single-factor authentication only; deferred |
| `STD-PWD-11` | Exact password handling | ASVS v5.0.0-6.2.8 | Verify the password exactly as received; do not truncate or case-transform | Yes | Passed directly to Argon2 verification |
| `STD-PWD-12` | Brute-force resistance | NIST SP 800-63B-4; OWASP Authentication Cheat Sheet; ASVS v5.0.0-6.3.1 | Throttle or rate-limit failed authentication attempts | Partial | Login limited to 5 attempts per IP per 60 seconds; in-memory only |

## 5. Password storage standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-STORE-01` | Password hashing algorithm | OWASP Password Storage Cheat Sheet; ASVS v5.0.0-6.2 | Use Argon2id, bcrypt, scrypt or PBKDF2 | Yes | Argon2id |
| `STD-STORE-02` | Argon2id parameters | OWASP Password Storage Cheat Sheet | Use a recommended memory/time/parallelism profile | Yes | `time_cost=2`, `memory_cost=19 * 1024` KiB, `parallelism=1` |
| `STD-STORE-03` | Plaintext password storage | OWASP Password Storage Cheat Sheet | Never store plaintext passwords | Yes | Only the Argon2id hash is stored |
| `STD-STORE-04` | Password logging | OWASP Logging Cheat Sheet; ASVS v5.0.0-16.2.5 | Never log passwords or password hashes | Yes | Passwords are not logged |
| `STD-STORE-05` | Peppering | OWASP Password Storage Cheat Sheet | Pepper is optional; if used, store it separately from the database | N/A | No pepper. This is acceptable under OWASP guidance because Argon2id hashing is already used. |

## 6. Session management standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-SESS-01` | New session on authentication | ASVS v5.0.0-7.2.4 | Generate a new session identifier after login | Yes | `session.clear()` before setting `user_id` |
| `STD-SESS-02` | Logout termination | ASVS v5.0.0-7.4.1 | Terminate the session on logout | Partial | Server clears the client session cookie. Flask’s client-side session means a copied cookie remains valid until expiry. |
| `STD-SESS-03` | Visible logout control | ASVS v5.0.0-7.4.4 | Authenticated pages provide a visible logout action | Yes | Logout form on the profile page |
| `STD-SESS-04` | `HttpOnly` cookie | OWASP Session Management Cheat Sheet; ASVS v5.0.0-3.3.4 | Session cookie inaccessible to JavaScript | Yes | `SESSION_COOKIE_HTTPONLY=True` |
| `STD-SESS-05` | `SameSite` cookie | OWASP Session Management Cheat Sheet; ASVS v5.0.0-3.3.2 | Restrict cross-site cookie sending | Yes | `SESSION_COOKIE_SAMESITE="Lax"` |
| `STD-SESS-06` | `Secure` cookie | OWASP Session Management Cheat Sheet; ASVS v5.0.0-3.3 | Send session cookie only over HTTPS | No | Disabled for local HTTP; must be enabled in HTTPS deployment |
| `STD-SESS-07` | Inactivity timeout | ASVS v5.0.0-7.3.1 | Enforce an inactivity timeout | No | Not implemented |
| `STD-SESS-08` | Absolute session lifetime | ASVS v5.0.0-7.3.2 | Enforce a maximum session lifetime | No | Not implemented |
| `STD-SESS-09` | Concurrent session policy | ASVS v5.0.0-7.1.2 | Document the permitted number of concurrent sessions | No | Not documented or enforced |
| `STD-SESS-10` | Session contents | OWASP Session Management Cheat Sheet; ASVS v5.0.0-14.3.3 | Do not store sensitive data in the session | Yes | Only `user_id` is stored |
| `STD-SESS-11` | Session cookie confidentiality | OWASP Session Management Cheat Sheet | Treat the cookie as signed, not encrypted | Yes | Flask signs the cookie; it is not treated as confidential storage |

## 7. CSRF standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-CSRF-01` | Token on unsafe methods | OWASP CSRF Prevention Cheat Sheet; ASVS v5.0.0-3.5.1 | Require and validate an anti-forgery token on state-changing requests | Yes | Global `CSRFProtect` applied to `POST`, `PUT`, `PATCH`, `DELETE` |
| `STD-CSRF-02` | Form token | OWASP CSRF Prevention Cheat Sheet | Include the token in every state-changing HTML form | Yes | Login, signup and logout forms include `csrf_token` |
| `STD-CSRF-03` | Logout method | OWASP CSRF Prevention Cheat Sheet; ASVS v5.0.0-7.4.1 | Logout must not be a state-changing GET | Yes | `POST /signout` |
| `STD-CSRF-04` | SameSite defence in depth | OWASP CSRF Prevention Cheat Sheet; ASVS v5.0.0-3.3.2 | Use `SameSite` as an additional layer | Yes | `SameSite=Lax` |
| `STD-CSRF-05` | Client-supplied token is transport data | OWASP CSRF Prevention Cheat Sheet | CSRF token must not enter the business DTO | Yes | Removed from the form payload before Pydantic validation |

## 8. Input validation standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-VAL-01` | Positive validation | OWASP Input Validation Cheat Sheet; ASVS v5.0.0-2.2.1 | Validate against allowlists, patterns and ranges | Partial | Auth payloads use Pydantic allowlists. Future feature payloads need the same pattern. |
| `STD-VAL-02` | Server-side validation | OWASP Input Validation Cheat Sheet; ASVS v5.0.0-2.2.2 | Never rely on client-side validation | Yes | Pydantic validation happens server-side |
| `STD-VAL-03` | Reject unexpected fields | OWASP Input Validation Cheat Sheet; ASVS v5.0.0-2.2.1 | Reject unknown or unexpected fields | Yes | `extra="forbid"` |
| `STD-VAL-04` | Canonicalisation | OWASP Input Validation Cheat Sheet; ASVS v5.0.0-1.1.1 | Normalise input consistently before validation/use | Partial | Usernames are normalised to lowercase. Other inputs are not yet canonicalised. |
| `STD-VAL-05` | Sanitisation vs output encoding | OWASP Input Validation Cheat Sheet; OWASP XSS Prevention Cheat Sheet | Prefer validation for input and contextual encoding for output | Partial | No ad hoc “sanitisation”; Jinja output escaping handles current HTML rendering. Future rich-text or HTML input would need explicit sanitisation. |

## 9. SQL injection standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-SQL-01` | Parameterised queries/ORM | OWASP SQL Injection Prevention Cheat Sheet; ASVS v5.0.0-1.2.4 | Never concatenate untrusted input into SQL | Yes | SQLAlchemy ORM and repository methods |
| `STD-SQL-02` | Query centralisation | OWASP SQL Injection Prevention Cheat Sheet | Keep query construction in the persistence layer | Yes | Queries are in repositories |
| `STD-SQL-03` | Raw SQL restriction | OWASP SQL Injection Prevention Cheat Sheet | Avoid raw SQL; parameterise it when unavoidable | Yes | No raw SQL in the auth flow |

## 10. XSS standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-XSS-01` | Output encoding | OWASP XSS Prevention Cheat Sheet; ASVS v5.0.0-1.2.1 | Contextually escape untrusted data in HTML output | Yes | Jinja autoescaping for `.html` templates |
| `STD-XSS-02` | Avoid unescaped output | OWASP XSS Prevention Cheat Sheet | Do not use `|safe`, `Markup` or equivalent on user data | Yes | No such usage in current templates |
| `STD-XSS-03` | Contextual encoding | OWASP XSS Prevention Cheat Sheet; ASVS v5.0.0-1.2.1 | Use different encoding for HTML, attributes, JavaScript, CSS and URLs | Partial | Current templates are simple HTML. Future JS/attribute contexts need explicit review. |
| `STD-XSS-04` | Template injection | ASVS v5.0.0-1.3.7 | Do not build templates from untrusted input | Yes | Templates are fixed files; no user-controlled template source |
| `STD-XSS-05` | DOM XSS | OWASP XSS Prevention Cheat Sheet | Avoid unsafe DOM sinks; validate/encode client-side data | N/A | No custom client-side JavaScript currently |
| `STD-XSS-06` | CSP defence in depth | OWASP XSS Prevention Cheat Sheet; OWASP Secure Headers Project | Use a Content Security Policy to reduce injected-script impact | No | Not implemented; see secure headers table |

## 11. Logging and monitoring standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-LOG-01` | Authentication events | OWASP Logging Cheat Sheet; ASVS v5.0.0-16.3.1 | Log successful and failed authentication | Yes | Login success and failure logged |
| `STD-LOG-02` | Security event coverage | OWASP Logging Cheat Sheet; ASVS v5.0.0-16.3 | Log logout, registration, rate-limit and validation events | Yes | Current handlers/decorators log these events |
| `STD-LOG-03` | UTC timestamps | ASVS v5.0.0-16.2.2; NIST SP 800-92 | Use synchronised UTC timestamps | Yes | `AppLogger` formats UTC ISO timestamps |
| `STD-LOG-04` | Sensitive data exclusion | OWASP Logging Cheat Sheet; ASVS v5.0.0-16.2.5 | Do not log passwords or secret values | Yes | Passwords are not logged |
| `STD-LOG-05` | Log inventory | ASVS v5.0.0-16.1.1; NIST SP 800-92 | Document events, format, storage, access and retention | No | No formal log inventory yet |
| `STD-LOG-06` | Log retention and access control | OWASP Logging Cheat Sheet; NIST SP 800-92 | Protect logs and define retention | No | File logs only; no rotation/retention policy |
| `STD-LOG-07` | Monitoring and alerting | OWASP Logging Cheat Sheet; NIST SP 800-92 | Review logs and alert on security-relevant patterns | No | Manual/file-based only |
| `STD-LOG-08` | Secure log transport | RFC 5425; NIST SP 800-92 | Use TLS when forwarding syslog to a remote collector | No | Not implemented; local files only |

## 12. Transport security standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-TLS-01` | HTTPS | OWASP Transport Layer Security Cheat Sheet; ASVS v5.0.0-12.2.1 | Encrypt all client-facing traffic with TLS | No | Development server is HTTP; production TLS not yet configured |
| `STD-TLS-02` | TLS version | OWASP Transport Layer Security Cheat Sheet; ASVS v5.0.0-12.1.1 | Prefer TLS 1.3; allow TLS 1.2 minimum | No | Deployment configuration not yet defined |
| `STD-TLS-03` | HSTS | OWASP Transport Layer Security Cheat Sheet; ASVS v5.0.0-3.4.1 | Send HSTS on HTTPS responses | No | Not implemented |
| `STD-TLS-04` | Secure session cookie | OWASP Session Management Cheat Sheet; ASVS v5.0.0-3.3 | Enable `SESSION_COOKIE_SECURE` under HTTPS | No | Commented out for local HTTP |
| `STD-TLS-05` | Proxy client IP | OWASP Transport Layer Security Cheat Sheet | Use trusted proxy configuration so `remote_addr` is correct | No | `ProxyFix` not configured; needed if deployed behind a reverse proxy |
| `STD-TLS-06` | TLS certificate | OWASP Transport Layer Security Cheat Sheet; ASVS v5.0.0-12.2.2 | Use a publicly trusted certificate | No | Deployment not yet configured |

## 13. Secure headers standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-HDR-01` | Content Security Policy | OWASP Secure Headers Project; OWASP XSS Prevention Cheat Sheet | Restrict script/style/connect sources | No | Not implemented |
| `STD-HDR-02` | `X-Content-Type-Options` | OWASP Secure Headers Project | Send `nosniff` | No | Not implemented |
| `STD-HDR-03` | `Referrer-Policy` | OWASP Secure Headers Project | Limit referrer leakage | No | Not implemented |
| `STD-HDR-04` | Frame protection | OWASP Secure Headers Project | Prevent clickjacking with `frame-ancestors`/`X-Frame-Options` | No | Not implemented |
| `STD-HDR-05` | Permissions Policy | OWASP Secure Headers Project | Disable unnecessary browser features | No | Not implemented |
| `STD-HDR-06` | HSTS | OWASP Secure Headers Project; ASVS v5.0.0-3.4.1 | Enforce HTTPS in browsers | No | Not implemented |

## 14. Configuration and secrets standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-CONF-01` | Secret key management | ASVS v5.0.0-13.3.1; OWASP Session Management Cheat Sheet | Keep signing secrets out of source code and build artefacts | No | `app.secret_key = "replace-in-prod"` is currently hardcoded |
| `STD-CONF-02` | Production debug mode | ASVS v5.0.0-13.4.2 | Disable debug mode in production | No | Development entry point uses `debug=True` |
| `STD-CONF-03` | Sensitive data in cookies | ASVS v5.0.0-14.3.3 | Do not store sensitive data in browser storage except session tokens | Yes | Only `user_id` is stored in the session |
| `STD-CONF-04` | Database file exposure | ASVS v5.0.0-13.4.1; OWASP Top 10:2021 A05 | Do not expose database or source-control metadata | Yes | `*.db` and `.git` are not served by the app; database files are git-ignored |

## 15. Dependency and supply-chain standards

| ID | Control | Standard / source | Expected practice | Implemented | Current state / decision |
|---|---|---|---|---|---|
| `STD-DEP-01` | Dependency pinning | OWASP Dependency-Check; NIST SP 800-218 | Pin versions and record dependencies | No | No requirements/lock file currently tracked |
| `STD-DEP-02` | Software composition analysis | OWASP Dependency-Check; NIST SP 800-218 | Scan dependencies for known vulnerabilities | No | Not yet run |
| `STD-DEP-03` | SBOM / provenance | NIST SP 800-218 | Produce an SBOM and verify supply-chain provenance | No | Full SBOM/signing is likely overkill for this project; a pinned dependency list plus SCA scan is the minimum reasonable target |
| `STD-DEP-04` | Vulnerability response | NIST SP 800-218 | Track, prioritise and patch vulnerable dependencies | No | No process documented yet |

## 16. Vulnerability mapping standards

| ID | Framework | Mapping target | Implemented | Current state / decision |
|---|---|---|---|---|
| `STD-MAP-01` | OWASP Top 10:2021 | Map implemented controls and known weaknesses to A01–A10 | No | Not documented yet |
| `STD-MAP-02` | MITRE CWE | Map vulnerabilities such as CWE-79, CWE-89, CWE-352, CWE-522, CWE-916 and CWE-209 | No | Not documented yet |
| `STD-MAP-03` | OWASP ASVS 5.0 | Map selected ASVS requirements to HLD sections and CT tests | Partial | ASVS chapters are selected; traceability still needs to be completed |
| `STD-MAP-04` | OWASP Top 10:2021 + CWE | Provide evidence for the required insecure/secure comparison | No | Insecure-branch vulnerability mapping still required |

## 17. HLD linking convention

Each HLD section should reference the standards it uses:

```markdown
## Standards applied

| Standard | HLD decision | SRS requirement | Verification |
|---|---|---|---|
| STD-USER-01 | Normalise usernames to lowercase | REQ-01.1 | CT-REG-00.2-01 |
| STD-PWD-01 | Password minimum length | REQ-01.1 | CT-REG-00.2-01 |
| STD-STORE-01 | Argon2id storage | REQ-01.2 | CT-REG-01.1-01 |
| STD-SESS-01 | Clear session on login | REQ-02.1 | CT-LOGI-02.1-01 |
| STD-CSRF-01 | CSRF token on unsafe methods | REQ-00.4–00.5 | CT-CSRF-00.4-01, CT-CSRF-00.5-01 |
| STD-LOG-01 | Log authentication events | REQ-02.2 | CT-LOGI-02.2-01, CT-LOGI-02.2-02 |
```

## 18. References

- [NIST63B] NIST, *Digital Identity Guidelines: Authentication and Authenticator Management*, SP 800-63B-4, 2025. https://csrc.nist.gov/pubs/sp/800/63/b/4/final
- [ASVS] OWASP, *Application Security Verification Standard 5.0.0*, 2025. https://owasp.org/www-project-application-security-verification-standard/
- [TOP10] OWASP, *OWASP Top 10:2021*. https://owasp.org/Top10/
- [CS-AUTH] OWASP, *Authentication Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- [CS-PASS] OWASP, *Password Storage Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- [CS-SESSION] OWASP, *Session Management Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- [CS-CSRF] OWASP, *Cross-Site Request Forgery Prevention Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- [CS-INPUT] OWASP, *Input Validation Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- [CS-SQLI] OWASP, *SQL Injection Prevention Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- [CS-XSS] OWASP, *Cross Site Scripting Prevention Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
- [CS-LOG] OWASP, *Logging Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- [CS-TLS] OWASP, *Transport Layer Security Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html
- [OWASP-SH] OWASP, *Secure Headers Project*. https://owasp.org/www-project-secure-headers/
- [OWASP-DC] OWASP, *Dependency-Check*. https://owasp.org/www-project-dependency-check/
- [NIST92] NIST, *Guide to Computer Security Log Management*, SP 800-92, 2006. https://csrc.nist.gov/pubs/sp/800/92/final
- [RFC5425] R. Moberg and R. Drummond, *Transport Layer Security (TLS) Transport Mapping for Syslog*, RFC 5425, 2009. https://www.rfc-editor.org/rfc/rfc5425
- [SSDF] NIST, *Secure Software Development Framework (SSDF) Version 1.1*, SP 800-218, 2022. https://csrc.nist.gov/pubs/sp/800/218/final
- [CWE] MITRE, *Common Weakness Enumeration*. https://cwe.mitre.org/

## 19. Standards decisions and known gaps

- Usernames are normalised to lowercase by the Pydantic filters before storage and lookup. Existing mixed-case rows would require a data migration if any exist.
- Password minimum length is 15, aligned with NIST SP 800-63B-4 for single-factor authentication.
- No peppering is used. OWASP treats peppering as optional when a strong password hash such as Argon2id is used.
- The Flask session is signed, not encrypted. Only `user_id` is stored, so this is acceptable for the current session contents.
- Logout clears the browser session cookie, but a copied client-side session cookie can remain valid until expiry. This is an accepted limitation of the current Flask session model.
- Logging is currently file-based. Log transport over TLS (RFC 5425), retention, access control and monitoring remain future work.
- Dependency pinning and software composition analysis are not yet implemented. A pinned requirements file plus a vulnerability scan is the minimum reasonable target; full SBOM and supply-chain signing are likely overkill for this project.
- OWASP Top 10 and CWE mapping has not yet been completed.
