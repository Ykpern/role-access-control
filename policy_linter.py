"""Least-privilege policy inventory including unresolved and orphan roles."""

from collections import defaultdict

def analyze(data):
    policy=data["policy"]
    roles=policy["roles"]
    memberships=defaultdict(list)
    unknown=[]
    permissions={}
    for user,assigned in sorted(policy["users"].items()):
        granted=set()
        for role in assigned:
            if role not in roles:
                unknown.append({"user":user,"role":role})
                continue
            memberships[role].append(user)
            granted.update(roles[role])
        permissions[user]=sorted(granted)
    duplicates=[]
    for left in sorted(roles):
        for right in sorted(roles):
            if left<right and set(roles[left])==set(roles[right]):
                duplicates.append([left,right])
    return {"effective_permissions":permissions,"unassigned_roles":sorted(set(roles)-set(memberships)),
            "unknown_assignments":unknown,"duplicate_roles":duplicates}
