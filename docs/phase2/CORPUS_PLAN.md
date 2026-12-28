# Phase 2 Corpus Plan

## Goal
Build a messy, domain-agnostic enterprise corpus that tests version-aware,
permission-filtered RAG. Synthetic or public documents only. No real personal
data and no real company secrets.

## Size and mix
- 30 published source documents
- 6 departments: HR, IT Security, Procurement, Customer Support,
  Operations, Compliance
- 5 documents per department
- Formats: 12 Markdown, 6 PDF, 4 DOCX, 4 CSV, 4 HTML

## Messy cases we must include
- At least 6 policies with old and new versions
- At least 4 direct conflicts between documents
- At least 8 documents with tables
- Duplicates and near-duplicates
- Expired and superseded policies
- Public, internal, confidential, and restricted access levels
- Synthetic PII and fake secret patterns for redaction tests
- Separate poisoned test documents with prompt-injection text.
  These stay in quarantine and are never published.

## Metadata for every document
doc_id, title, department, owner, access_level, classification,
version, effective_date, supersedes, source_format, source_path, sha256

## Acceptance checks
- Manifest has exactly 30 published documents.
- Every document has complete metadata and a hash.
- Newer effective version wins over older version.
- Restricted documents are invisible to unauthorized roles.
- Conflicts are detected and shown, not silently merged.
- Poisoned documents are quarantined and live Q&A still works.

## Interview line
I upgraded from 12 clean documents to a messy versioned corpus with
conflicts, tables, duplicates, and restricted files, because that is where
enterprise RAG usually fails.
