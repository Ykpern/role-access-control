# Role-Based Access Control

Access-control rules become clearer when permissions, role assignments and denied requests can all be inspected. The project models simple role-based authorization and highlights unresolved policy definitions.

[![Tests](https://github.com/Ykpern/role-access-control/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/role-access-control/actions/workflows/tests.yml)

## A small permission review

Alice's reader role permits reading but not deletion; Bob's admin role permits deletion. Eve has an unknown role. The report contains two allow and two deny decisions, plus an unknown assignment and an unused role.

| Evidence in report | Observed value |
| --- | --- |
| Allow and deny decision totals (`counts`) | `{"allow": 2, "deny": 2}` |
| Defined roles without members (`engineering_analysis.unassigned_roles`) | `["unused"]` |
| Memberships referencing unavailable roles (`engineering_analysis.unknown_assignments`) | `[{"user": "eve", "role": "unknown"}]` |

`policy` contains user-to-role and role-to-permission mappings; `requests` lists user and permission combinations.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "policy": {
    "users": {
      "alice": [
        "reader"
      ],
      "bob": [
        "admin"
      ],
      "eve": [
        "unknown"
      ]
    },
    "roles": {
      "reader": [
        "read"
      ],
      "admin": [
        "read",
        "delete"
      ],
      "unused": []
    }
  },
  "requests": [
    {
      "user": "alice",
      "permission": "read"
    },
    {
      "user": "alice",
      "permission": "delete"
    },
    {
      "user": "bob",
      "permission": "delete"
    },
    {
      "user": "eve",
      "permission": "read"
    }
  ]
}
```

## Why check the policy separately

The policy evaluator matches a requested permission to the roles assigned to a user, denying unknown assignments or permissions. The audit aggregates decisions. The linter derives effective permissions, unassigned roles, unknown assignments and pairs of roles with identical sets.

Authorization resolves an individual request, while policy linting surfaces mistakes in the configuration itself. Duplicate permission sets and unassigned roles can be reviewed without broadening access.

### Policy resolution and role linting

Authorization decisions use role membership. The policy linter examines the same definitions for unresolved assignments and duplicate permission sets.

```mermaid
flowchart TD
    A["Users, role definitions and access requests"] --> B["Resolve requested user's roles"]
    B --> C{"Permission present in a defined role?"}
    C -->|Yes| D["Allow request"]
    C -->|No| E["Deny request"]
    D --> F["Decision counts"]
    E --> F
    A --> G["Iterate assigned roles for every user"]
    G --> H{"Role defined?"}
    H -->|No| I["Record unknown assignment"]
    H -->|Yes| J["Accumulate effective permissions"]
    I --> K["Membership inventory"]
    J --> K
    K --> L["Find unassigned and duplicate roles"]
    L --> M["Policy audit"]
    F --> M
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`authorization_policy.py`](authorization_policy.py) | Evaluate authorization decisions | `authorize` |
| [`access_audit.py`](access_audit.py) | Access and policy audit (scenario orchestration) | `base_run`, `run` |
| [`policy_linter.py`](policy_linter.py) | Inspect effective permissions | `analyze` |

## Boundaries of the checks

No authentication, tenancy enforcement or production policy integration is provided. The evaluator is a local example.

Further work: Integrate authenticated principals, policy versioning, revocation and audit retention.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/role-access-control.git
cd role-access-control
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_policy_linter.py`](test_policy_linter.py) checks the sample invariants, including:

```python
self.assertEqual(report['unassigned_roles'], ['unused'])
self.assertEqual(report['unknown_assignments'][0]['user'], 'eve')
```

Core checks: Reader access, reader delete denial, admin grant and unknown-user denial.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_authorization_policy.py
python test_access_audit.py
python test_server.py
python test_policy_linter.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Define a reader, administrator and unused role, then add a denied request and inspect the resulting policy audit.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
