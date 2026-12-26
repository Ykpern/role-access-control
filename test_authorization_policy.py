from authorization_policy import authorize
policy = {'users': {'alice': ['reader'], 'bob': ['admin']}, 'roles': {'reader': ['read'], 'admin': ['read', 'delete']}}
assert authorize(policy, 'alice', 'read')['decision'] == 'allow'
assert authorize(policy, 'alice', 'delete')['decision'] == 'deny'
assert authorize(policy, 'bob', 'delete')['decision'] == 'allow'
assert authorize(policy, 'unknown', 'read')['decision'] == 'deny'
print('4 checks passed')
