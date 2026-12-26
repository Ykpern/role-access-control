import argparse
import json
from pathlib import Path

def authorize(policy, user, permission):
    roles = policy.get('users', {}).get(user, [])
    allowed = any((permission in policy.get('roles', {}).get(role, []) for role in roles))
    return {'user': user, 'permission': permission, 'decision': 'allow' if allowed else 'deny'}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('policy', type=Path)
    p.add_argument('user')
    p.add_argument('permission')
    a = p.parse_args()
    print(json.dumps(authorize(json.loads(a.policy.read_text()), a.user, a.permission)))
