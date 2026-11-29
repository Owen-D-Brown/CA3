Requirements	:
Define your web application. Describe what you are building. Set out the product scope by detailing what it can and cannot do.

Functional Requirements:
Describe the Functional requirements these describe what the software should do for example.

    • The web application should offer the ability to create a user account.
    • The web application should allow the user to create a blog post.
    • The web application should allow the user the ability to edit their blog post.
    • The web application should allow an administrator the ability to delete a blog post.

The purpose of the functional requirements is to understand and define what is required from the software. Requirement validation aims to verify that the collected requirements are complete and free of errors. These requirements will be the basis of the Use-Case diagram and Use Case Descriptions.
Non-Functional Requirements:
Non-Functional Requirements define how well a software should perform they cover areas such as speed, security reliability and useability. The requirements for your web application should be Specific Measurable Attainable Relevant and Time-bound SMART. Use the chrome developer tools lighthouse feature to assist you with this section. This can provide report on the following.
• Performance.
• Accessibility
• Search Engine Optimisation SEO 


# Functional Requirements

## High-Level Definitions

- **REQ-01** A user shall be able to create an account.
- **REQ-02** A registered user shall be able to authenticate a session.
- **REQ-03** An authenticated user shall be able to terminate their session.
- 

## Low-Level Definitions

### REQ-00 – Request Validation

- **REQ-00.1** The system shall validate incoming POST request payloads against the schema defined for the corresponding endpoint.
- **REQ-00.2** The system shall reject requests containing payloads that do not conform to the corresponding schema.
- **REQ-00.3** The system shall return an appropriate client error response when request payload validation fails.
- **REQ-00.4** The system shall accept state-changing requests that include a valid CSRF token.
- **REQ-00.5** The system shall reject state-changing requests that do not include a valid CSRF token.

### REQ-01 – Account Registration

- **REQ-01.1** The system shall create an account when all submitted registration details are valid.
- **REQ-01.2** The system shall store account passwords as a memory-hard one-way hash (Argon2id) and shall never store or log the plaintext password.
- **REQ-01.3** The system shall reject registration using an email address already associated with an account.
- **REQ-01.4** The system shall reject registration using a username already associated with an account.
- **REQ-01.5** The system shall prevent further registration attempts from a source IP address after five registration attempts within a rolling 300-second window.
- **REQ-01.6** The system shall automatically authenticate newly registered users and redirect them to their profile page following successful account creation.

### REQ-02 – User Authentication

- **REQ-02.1** The system shall authenticate a user when the submitted username and password match the credentials of an existing account.
- **REQ-02.2** The system shall reject authentication attempts when the submitted username and password do not match an existing account.
- **REQ-02.3** The system shall redirect users to their profile page following successful authentication.
- **REQ-02.4** The system shall prevent further login attempts from a source IP address after five attempts within a rolling 60-second window.

### REQ-03 – User Logout

- **REQ-03.1** The system shall terminate the authenticated user's session upon a logout request.
- **REQ-03.2** The system shall prevent access to authenticated resources following successful session termination.
- **REQ-03.3** The system shall redirect the user to the home page following successful logout.

Ive tried to be through in keeping Client Tests 1-1 with LLDs, but some like 00.1 is rolled up at each point it is applicable. This 
is visible in the coverage table

