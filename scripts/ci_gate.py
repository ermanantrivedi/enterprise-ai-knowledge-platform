import json, pathlib
r=json.loads(pathlib.Path("eval/phase2/hard_results.json").read_text())
methods=r.get("methods",r)
def m(name,key): return methods[name][key]
assert m("dense","answer_recall_at_5")>=0.99
assert m("hybrid","answer_recall_at_5")>=0.99
assert m("hybrid","conflict_pair_recall_at_5")>=0.99
assert r["evidence_passed"]>=19, r["evidence_passed"]
assert r["permission_leaks"]==0
print("CI gate passed: evidence",r["evidence_passed"],"/20, leaks 0")
