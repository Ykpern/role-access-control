# Role-Based Access Control

[![Tests](https://github.com/Ykpern/role-access-control/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/role-access-control/actions/workflows/tests.yml)

Access-control rules become clearer when permissions, role assignments and denied requests can all be inspected. The project models simple role-based authorization and highlights unresolved policy definitions.

## How it works

The policy evaluator matches a requested permission to the roles assigned to a user, denying unknown assignments or permissions. The audit aggregates decisions. The linter derives effective permissions, unassigned roles, unknown assignments and pairs of roles with identical sets.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/role-access-control.git
cd role-access-control
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`policy` contains user-to-role and role-to-permission mappings; `requests` lists user and permission combinations.

| Field | Shape in the fixture |
| --- | --- |
| `policy` | object (2 keys) |
| `requests` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `counts` | Allow and deny decision totals | `{"allow": 2, "deny": 2}` |
| `engineering_analysis.unassigned_roles` | Defined roles without members | `["unused"]` |
| `engineering_analysis.unknown_assignments` | Memberships referencing unavailable roles | `[{"user": "eve", "role": "unknown"}]` |

The `engineering_analysis` section comes from `policy_linter.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Define a reader, administrator and unused role, then add a denied request and inspect the resulting policy audit.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`authorization_policy.py`](authorization_policy.py) | Evaluate authorization decisions. |
| [`access_audit.py`](access_audit.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`policy_linter.py`](policy_linter.py) | Inspect effective permissions. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Reader access, reader delete denial, admin grant and unknown-user denial.

The scenario and `policy_linter.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_policy_linter.py`](test_policy_linter.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['unassigned_roles'], ['unused'])
self.assertEqual(report['unknown_assignments'][0]['user'], 'eve')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_authorization_policy.py
python test_access_audit.py
python test_server.py
python test_policy_linter.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No authentication, tenancy enforcement or production policy integration is provided. The evaluator is a local example.

A natural next step would be to integrate authenticated principals, policy versioning, revocation and audit retention.
