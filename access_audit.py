"""Evaluate a full access-request matrix, report matched role evidence, flag roles with no members and summarize default-deny decisions."""
from collections import Counter
from authorization_policy import authorize

def base_run(data):
    policy = data['policy']
    roles = policy.get('roles', {})
    users = policy.get('users', {})
    undefined = sorted({role for assigned in users.values() for role in assigned if role not in roles})
    reports = []
    for req in data['requests']:
        user, permission = (req['user'], req['permission'])
        decision = authorize(policy, user, permission)
        decision['matching_roles'] = [r for r in users.get(user, []) if permission in roles.get(r, [])]
        reports.append(decision)
    tally = Counter((r['decision'] for r in reports))
    return {'decisions': reports, 'counts': dict(tally), 'undefined_roles': undefined, 'unused_roles': sorted(set(roles) - {r for assigned in users.values() for r in assigned})}


from policy_linter import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
