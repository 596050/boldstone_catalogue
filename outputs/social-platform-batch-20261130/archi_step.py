import json,sys
from archi_ui import action
print(json.dumps(action(int(sys.argv[1]), sys.stdin.read(),sys.argv[2] if len(sys.argv)>2 else 'inspect',sys.argv[3] if len(sys.argv)>3 else None),ensure_ascii=False,indent=2))
