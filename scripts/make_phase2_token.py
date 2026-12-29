import sys
sys.path.insert(0, "src")
from phase2_auth import create_token
role = sys.argv[1] if len(sys.argv) > 1 else "employee"
subject = sys.argv[2] if len(sys.argv) > 2 else f"demo-{role}"
print(create_token(subject, role))
