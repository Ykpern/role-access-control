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
