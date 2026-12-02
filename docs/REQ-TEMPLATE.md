Derive the HLD from the Feature Name. Derive the Flow Diagram from the HLD. Derive the LLDs from the Flow Diagram. 
Derive the Use Case from the LLDs and Flow Diagram, Derive the Tests from the LLDs and Use Case.
# FEATURE NAME 

## High Level Definitions
- Single identified High Level Definition, recorded as:
- **REQ-NN** Decription

## Low Level Definitions
- Derived Low Level Definitions from the High Level Definitions. 
- Should identify all feature exit points. Create a flow diagram to assist with identifying these. 
- Should identify any additional verification or branch results that are not exit points. 
- Should be named in the following convention:
  - REQ-[HLD_ID]-NN
  - eg. REG-02-01, Reg-02-02...

## Diagrams
- Optional, any UML diagrams created to support the feature. 
- A basic flow diagram is ideal. 

## Use Case
- Use Case created with the use case editing tool. Use case should be derived from flow diagram and LLDs. 
- Branches / Flows of the use case should be reflective of the flow diagram and identified LLDs. 

## Tests
- Identify the tests needed to fully verify this feature. 
- CT are client tests and test system functionality. 
- PW are playwright tests and test user experience and journey. 
- CT tests should ideally be mapped to your LLDs 1-1, but not strictly
- CT tests should include any additional requirements, such as the REQ-00 family of schema filtering requirements. 
- Tests are in the format:
  - *CT-FEATURE-LLD_ID_TEST_NUMBER*
  - *PW-FEATURE-LLD_ID_TEST_NUMBER*
  - EG: CT-REG-01.5-01

## Code Considerations:

- For each layer list directory → file → symbol → fields/signatures. Write `None` if a layer is unaffected, so a reviewer can see it was considered.
- /models
  - ORM table classes and fields (columns, types, constraints).
- /repositories
  - Repository functions with full signatures; note whether the method commits or the service owns the transaction.
- /services
  - Service class, DTOs, status enums and method signatures; note transaction boundaries and which repositories are used.
- /static
  - Stylesheets, scripts and images added or changed.
- /templates
  - Template files and what they `displays`, `submits` and `interactables` (button/link text and target route).
- /app.py
  - Routes (method and path), decorators, auth gate, CSRF and status codes, plus any `create_app` wiring.
- /decorators.py
  - Pydantic filter models and field rules, `request_filter` usage, `rate_limiter` configuration.
- /(any_additional_py_files)
  - Any other module touched (e.g. `session_auth.py`, `password_validator.py`, `app_logging.py`) and the symbol changed.