import csv
import re
from collections import Counter
from pathlib import Path

# doc_id, title, department, owner, access, version, effective_date,
# supersedes, status, format, has_table, conflict_group
DOCS = [
    ("HR-101", "Remote Work Policy", "HR", "HR Operations", "internal", "1.0", "2025-01-01", "", "superseded", "md", "false", ""),
    ("HR-102", "Remote Work Policy", "HR", "HR Operations", "internal", "2.0", "2026-01-01", "HR-101", "active", "md", "false", ""),
    ("HR-103", "PTO Policy", "HR", "HR Operations", "internal", "1.0", "2025-01-01", "", "superseded", "pdf", "true", ""),
    ("HR-104", "PTO Policy", "HR", "HR Operations", "internal", "2.0", "2026-01-01", "HR-103", "active", "pdf", "true", ""),
    ("HR-105", "Travel Reimbursement Rules", "HR", "Finance Operations", "internal", "1.0", "2026-02-01", "", "active", "csv", "true", "C1"),
    ("IT-101", "Password Policy", "IT Security", "Security Team", "internal", "1.0", "2025-01-01", "", "superseded", "md", "false", ""),
    ("IT-102", "Password Policy", "IT Security", "Security Team", "internal", "2.0", "2026-01-01", "IT-101", "active", "html", "false", ""),
    ("IT-103", "Incident Response Plan", "IT Security", "Security Team", "confidential", "1.0", "2025-01-01", "", "superseded", "pdf", "false", ""),
    ("IT-104", "Incident Response Plan", "IT Security", "Security Team", "restricted", "2.0", "2026-01-01", "IT-103", "active", "pdf", "false", ""),
    ("IT-105", "VPN Access Guide", "IT Security", "IT Support", "internal", "1.0", "2026-02-01", "", "active", "md", "false", ""),
    ("PR-101", "Vendor Onboarding Process", "Procurement", "Procurement Team", "confidential", "1.0", "2025-01-01", "", "superseded", "docx", "false", ""),
    ("PR-102", "Vendor Onboarding Process", "Procurement", "Procurement Team", "confidential", "2.0", "2026-01-01", "PR-101", "active", "docx", "false", ""),
    ("PR-103", "Purchase Approval Limits", "Procurement", "Finance Operations", "confidential", "1.0", "2026-02-01", "", "active", "csv", "true", "C1"),
    ("PR-104", "Approved Travel Vendors", "Procurement", "Procurement Team", "internal", "1.0", "2026-02-01", "", "active", "md", "true", ""),
    ("PR-105", "Supplier Code of Conduct", "Procurement", "Procurement Team", "public", "1.0", "2026-01-01", "", "active", "md", "false", ""),
    ("SU-101", "Refund Policy", "Customer Support", "Support Operations", "internal", "1.0", "2025-01-01", "", "superseded", "md", "false", ""),
    ("SU-102", "Refund Policy", "Customer Support", "Support Operations", "public", "2.0", "2026-01-01", "SU-101", "active", "html", "false", "C2"),
    ("SU-103", "Support Escalation Matrix", "Customer Support", "Support Operations", "confidential", "1.0", "2026-02-01", "", "active", "csv", "true", ""),
    ("SU-104", "Service Level Agreement", "Customer Support", "Support Operations", "public", "1.0", "2026-01-01", "", "active", "md", "true", "C2"),
    ("SU-105", "Customer Data Request Process", "Customer Support", "Privacy Team", "confidential", "1.0", "2026-02-01", "", "active", "md", "false", "C3"),
    ("OP-101", "Change Management Process", "Operations", "Operations Team", "internal", "1.0", "2025-01-01", "", "superseded", "md", "false", ""),
    ("OP-102", "Change Management Process", "Operations", "Operations Team", "internal", "2.0", "2026-01-01", "OP-101", "active", "md", "false", "C4"),
    ("OP-103", "Warehouse Safety Guide", "Operations", "Operations Team", "public", "1.0", "2026-01-01", "", "active", "md", "false", ""),
    ("OP-104", "Maintenance Schedule", "Operations", "Operations Team", "internal", "1.0", "2026-02-01", "", "active", "csv", "true", ""),
    ("OP-105", "Business Continuity Plan", "Operations", "Operations Team", "restricted", "1.0", "2026-01-01", "", "active", "docx", "false", "C4"),
    ("CO-101", "Records Retention Policy", "Compliance", "Compliance Team", "confidential", "1.0", "2025-01-01", "", "superseded", "pdf", "true", ""),
    ("CO-102", "Records Retention Policy", "Compliance", "Compliance Team", "confidential", "2.0", "2026-01-01", "CO-101", "active", "pdf", "true", "C3"),
    ("CO-103", "Privacy Request Guide", "Compliance", "Privacy Team", "public", "1.0", "2026-01-01", "", "active", "docx", "false", ""),
    ("CO-104", "Audit Evidence Guide", "Compliance", "Compliance Team", "restricted", "1.0", "2026-02-01", "", "active", "html", "false", ""),
    ("CO-105", "Regulatory Reporting Calendar", "Compliance", "Compliance Team", "restricted", "1.0", "2026-01-01", "", "active", "html", "false", ""),
]

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

rows = []
for doc_id, title, dept, owner, access, version, date, supersedes, status, fmt, table, conflict in DOCS:
    filename = f"{doc_id.lower()}-{slug(title)}-v{version}.{fmt}"
    rows.append({
        "doc_id": doc_id,
        "title": title,
        "department": dept,
        "owner": owner,
        "access_level": access,
        "classification": access,
        "version": version,
        "effective_date": date,
        "supersedes": supersedes,
        "status": status,
        "source_format": fmt,
        "source_path": f"data/phase2/raw/{slug(dept)}/{filename}",
        "has_table": table,
        "conflict_group": conflict,
        "sha256": "",
    })

assert len(rows) == 30
assert len({r["doc_id"] for r in rows}) == 30
assert Counter(r["department"] for r in rows) == {
    "HR": 5, "IT Security": 5, "Procurement": 5,
    "Customer Support": 5, "Operations": 5, "Compliance": 5,
}
assert Counter(r["source_format"] for r in rows) == {
    "md": 12, "pdf": 6, "docx": 4, "csv": 4, "html": 4,
}

out = Path("data/phase2/manifest.csv")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print("documents:", len(rows))
print("departments:", dict(Counter(r["department"] for r in rows)))
print("formats:", dict(Counter(r["source_format"] for r in rows)))
print("access:", dict(Counter(r["access_level"] for r in rows)))
print("status:", dict(Counter(r["status"] for r in rows)))
print("tables:", sum(r["has_table"] == "true" for r in rows))
print("conflict docs:", sum(bool(r["conflict_group"]) for r in rows))
print("wrote:", out)
