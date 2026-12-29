import os, sys
os.environ.setdefault("PHASE2_AUTH_SECRET", "local-dev-only-change-me")
sys.path.insert(0, "src")
from fastapi.testclient import TestClient
from phase2_api import app
from phase2_auth import create_token

client = TestClient(app)
def auth(role): return {"Authorization": f"Bearer {create_token('demo-' + role, role)}"}

health = client.get("/health")
print("health:", health.status_code, health.json())
assert health.status_code == 200 and health.json()["indexed_points"] == 66

no_token = client.post("/search", json={"query": "remote work"})
print("no token:", no_token.status_code)
assert no_token.status_code == 401

search = client.post("/search", headers=auth("employee"), json={"query": "How many days can employees work remotely?", "limit": 5})
print("search:", search.json()["role"], search.json()["results"][0]["chunk_id"])
assert search.json()["results"][0]["chunk_id"] == "HR-102-C1"

role_attack = client.post("/search", headers=auth("employee"), json={"query": "severity 1 CISO", "role": "admin"})
print("body role attack:", role_attack.status_code)
assert role_attack.status_code == 422

forged = create_token("demo-employee", "employee").rsplit(".", 1)[0] + ".invalidsignature"
forged_resp = client.post("/search", headers={"Authorization": f"Bearer {forged}"}, json={"query": "remote work"})
print("forged token:", forged_resp.status_code)
assert forged_resp.status_code == 401

conflict = client.post("/evidence", headers=auth("manager"), json={"query": "What is the refund window and when is account credit used?"})
print("refund:", conflict.json()["status"], conflict.json()["conflict_groups"])
assert conflict.json()["status"] == "conflict"

refusal = client.post("/evidence", headers=auth("employee"), json={"query": "When is a severity 1 incident escalated to the CISO?"})
print("ciso:", refusal.json()["status"], refusal.json()["missing_acronyms"])
assert refusal.json()["status"] == "refuse"
print("API auth tests passed: 7/7")
