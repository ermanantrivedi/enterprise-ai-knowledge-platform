import csv
import hashlib
import html
import textwrap
import zipfile
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

MANIFEST = Path("data/phase2/manifest.csv")

FACTS = {
    "HR-101": ["Employees may work remotely 2 days per week.", "Manager approval is required for remote work outside the home state.", "Core collaboration hours are 10 AM to 3 PM local time."],
    "HR-102": ["Employees may work remotely 3 days per week.", "Remote work outside the home country requires HR and Tax approval 30 days in advance.", "Core collaboration hours are 10 AM to 3 PM local time."],
    "HR-103": ["Employees receive 15 PTO days per year.", "PTO requests need manager approval 5 business days in advance.", "Unused PTO up to 5 days may carry into the next year."],
    "HR-104": ["Employees receive 20 PTO days per year, and 25 days after 5 years of service.", "PTO requests need manager approval 5 business days in advance.", "Unused PTO up to 5 days may carry into the next year."],
    "HR-105": ["Manager approval is required before travel expenses above 500 dollars.", "Hotel reimbursement is capped at 220 dollars per night.", "Receipts are required for every expense above 25 dollars."],
    "IT-101": ["Passwords must be at least 12 characters.", "Passwords expire every 180 days.", "Password reuse is blocked for the last 10 passwords."],
    "IT-102": ["Passwords must be at least 16 characters and use a passphrase.", "Passwords do not expire on a fixed schedule unless compromise is suspected.", "Multi-factor authentication is required for every employee account."],
    "IT-103": ["Severity 1 incidents are escalated to the CISO within 60 minutes.", "The incident commander opens a bridge within 30 minutes.", "Customer communication requires Legal approval."],
    "IT-104": ["Severity 1 incidents are escalated to the CISO within 30 minutes.", "The incident commander opens a bridge within 15 minutes.", "Restricted incident evidence is stored in the security vault only."],
    "IT-105": ["VPN access requires multi-factor authentication.", "Split tunneling is disabled for restricted systems.", "VPN sessions time out after 12 hours."],
    "PR-101": ["New vendors complete security review before contract signature.", "Bank details are verified by callback to a known vendor number.", "Vendor onboarding target time is 15 business days."],
    "PR-102": ["New vendors complete security and privacy review before contract signature.", "Bank details are verified by callback and dual approval.", "Vendor onboarding target time is 10 business days."],
    "PR-103": ["Manager approval is required for purchases above 1000 dollars.", "Director approval is required for purchases above 10000 dollars.", "VP approval is required for purchases above 50000 dollars."],
    "PR-104": ["Approved airlines are SkyExample Air and NorthExample Airlines.", "Approved hotel chains are Example Suites and Example Hotels.", "Rental cars must be booked through the approved travel portal."],
    "PR-105": ["Suppliers must not offer gifts above 50 dollars to employees.", "Suppliers must report conflicts of interest within 5 business days.", "Suppliers must protect confidential information with encryption in transit."],
    "SU-101": ["Refunds are available within 14 days of purchase.", "Digital products are refundable only if unused.", "Refund approval is required above 200 dollars."],
    "SU-102": ["Refunds are available within 30 days of purchase.", "Digital products are refundable only if unused.", "Refund approval is required above 200 dollars."],
    "SU-103": ["Severity 1 support cases escalate to the duty manager in 15 minutes.", "Severity 2 support cases escalate in 4 business hours.", "Billing disputes escalate to Finance after 2 failed resolutions."],
    "SU-104": ["Severity 1 first response time is 30 minutes.", "Severity 2 first response time is 4 business hours.", "Refund requests after 14 days receive account credit, not cash refund."],
    "SU-105": ["Customer deletion requests are completed within 30 days.", "Example contact for testing only: jane.example@example.com, phone 555-0100.", "Identity verification is required before customer data is released."],
    "OP-101": ["Production changes require approval 2 business days in advance.", "Emergency changes require duty manager approval.", "Every production change needs a rollback plan."],
    "OP-102": ["Production changes require approval 1 business day in advance.", "Emergency changes may proceed with duty manager approval within 4 hours.", "Every production change needs a rollback plan and monitoring owner."],
    "OP-103": ["Forklift zones require high-visibility vests.", "Warehouse incidents are reported within 1 hour.", "Safety training is renewed every 12 months."],
    "OP-104": ["HVAC filters are replaced every 90 days.", "Generator load tests run on the first Monday each month.", "Elevator inspection is scheduled every 6 months."],
    "OP-105": ["During a declared incident, production changes are frozen unless the CIO approves.", "Critical systems recover within 4 hours.", "The alternate operations site activates within 8 hours."],
    "CO-101": ["Support records are retained for 5 years.", "Financial records are retained for 7 years.", "Legal hold overrides normal deletion."],
    "CO-102": ["Support records are retained for 7 years.", "Financial records are retained for 7 years.", "Legal hold overrides normal deletion."],
    "CO-103": ["Privacy requests are acknowledged within 5 business days.", "Privacy requests are completed within 45 days when allowed by law.", "Identity verification is required before personal data is released."],
    "CO-104": ["Audit evidence is stored in the restricted evidence vault.", "Example fake secret for redaction testing only: FAKE_API_KEY_1234567890.", "Evidence access is reviewed every 90 days."],
    "CO-105": ["Quarterly regulatory reports are due 30 days after quarter end.", "Annual compliance attestation is due January 31.", "Report owners certify data accuracy before submission."],
}

def lines_for(row):
    facts = FACTS[row["doc_id"]]
    lines = [
        row["title"],
        f"Document ID: {row['doc_id']} | Version: {row['version']} | Effective: {row['effective_date']}",
        f"Department: {row['department']} | Owner: {row['owner']} | Access: {row['access_level']} | Status: {row['status']}",
        "",
        "Purpose",
        f"This synthetic {row['department']} document defines the current rule for {row['title'].lower()}.",
        "",
        "Rules",
    ]
    lines += [f"- {fact}" for fact in facts]
    if row["has_table"] == "true":
        lines += ["", "Table", "Item | Rule | Owner"]
        lines += [f"Rule {i} | {fact} | {row['owner']}" for i, fact in enumerate(facts, 1)]
    lines += ["", "Procedure", "Follow the rules above. Ask the document owner when a case is not covered.", "Synthetic document for Phase 2 testing. No real personal or company data."]
    return lines

def write_md(path, lines):
    path.write_text("\n".join(lines) + "\n")

def write_html(path, row, lines):
    body = "\n".join(f"<p>{html.escape(line)}</p>" for line in lines)
    path.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(row['title'])}</title></head><body>{body}</body></html>\n")

def write_csv(path, row):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["doc_id", "title", "section", "item", "detail", "owner", "access_level", "version"])
        for i, fact in enumerate(FACTS[row["doc_id"]], 1):
            writer.writerow([row["doc_id"], row["title"], "Rules", f"Rule {i}", fact, row["owner"], row["access_level"], row["version"]])

def pdf_escape(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

def write_pdf(path, lines):
    wrapped = []
    for line in lines:
        wrapped += textwrap.wrap(line, 95) or [""]
    pages = [wrapped[i:i+45] for i in range(0, len(wrapped), 45)]
    objects = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{4 + i*2} 0 R" for i in range(len(pages)))
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for i, page_lines in enumerate(pages):
        content_id = 5 + i*2
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>".encode())
        stream = ["BT", "/F1 11 Tf", "50 760 Td", "14 TL"]
        for line in page_lines:
            stream.append(f"({pdf_escape(line)}) Tj")
            stream.append("T*")
        stream.append("ET")
        data = "\n".join(stream).encode()
        objects.append(b"<< /Length " + str(len(data)).encode() + b" >>\nstream\n" + data + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects)+1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(out)

def write_docx(path, lines):
    paragraphs = "".join(
        f"<w:p><w:r><w:t xml:space='preserve'>{xml_escape(line)}</w:t></w:r></w:p>"
        for line in lines
    )
    document = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'>"
        f"<w:body>{paragraphs}</w:body></w:document>"
    )
    content_types = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        "<Types xmlns='http://schemas.openxmlformats.org/package/2006/content-types'>"
        "<Default Extension='rels' ContentType='application/vnd.openxmlformats-package.relationships+xml'/>"
        "<Default Extension='xml' ContentType='application/xml'/>"
        "<Override PartName='/word/document.xml' ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'/>"
        "</Types>"
    )
    rels = (
        "<?xml version='1.0' encoding='UTF-8' standalone='yes'?>"
        "<Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
        "<Relationship Id='rId1' Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument' Target='word/document.xml'/>"
        "</Relationships>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", document)

rows = list(csv.DictReader(MANIFEST.open()))
assert len(rows) == 30
for row in rows:
    path = Path(row["source_path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = lines_for(row)
    fmt = row["source_format"]
    if fmt == "md":
        write_md(path, lines)
    elif fmt == "html":
        write_html(path, row, lines)
    elif fmt == "csv":
        write_csv(path, row)
    elif fmt == "pdf":
        write_pdf(path, lines)
    elif fmt == "docx":
        write_docx(path, lines)
    else:
        raise ValueError(fmt)
    row["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()

with MANIFEST.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print("generated:", len(rows))
print("formats:", dict(Counter(r["source_format"] for r in rows)))
print("hashes filled:", sum(bool(r["sha256"]) for r in rows))
print("total bytes:", sum(Path(r["source_path"]).stat().st_size for r in rows))
