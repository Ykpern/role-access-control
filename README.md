# Role-Based Access Control

Evaluate a role-permission policy with explicit default-deny decisions and generate structured audit records. Demonstration only, not production authentication.

## Run

```sh
python app.py policy.json alice report:read
python app.py policy.json alice report:delete
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Authorization policy evaluation

Look up the user's roles and scan the role permissions for an exact match. Unknown users and permissions receive a deny decision.

## Data contract and behavior

JSON policy includes users and roles maps. Decisions contain the principal, permission and allow/deny result.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Reader access, reader delete denial, admin grant and unknown-user denial.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Integrate authenticated principals, policy versioning, revocation and audit retention.
