# Interview Q&A

## 60-second pitch

I built a domain-agnostic enterprise AI knowledge platform. It ingests documents with department, owner, version, and access metadata, validates them against a configurable taxonomy, embeds chunks in DuckDB, filters by role before ranking, and answers with citations or refusal. I evaluated it on 50 questions covering answerable, permission, and unanswerable cases, and compared two local models on quality, latency, tokens, and cost. The main lesson was that trust features need measurement: citation accuracy started at 61.1% and reached 100% on this synthetic set after I found and fixed the causes.

## Why domain-agnostic?

I did not want the project tied to healthcare or finance. Enterprise customers differ in documents and taxonomy, but the platform problems repeat: metadata, access control, retrieval, citations, refusal, and evaluation. The taxonomy is configuration, so a new customer brings documents and access rules without changing the core.

## How do permissions work?

Each document has an access level and each role maps to allowed levels. Retrieval filters chunks in SQL before ranking. Restricted chunks never enter the candidate set for employee or guest roles. I tested this directly: an employee asking about severity 1 incident escalation got a refusal, while an admin got the cited 30-minute answer.

## Why filter before ranking?

Filtering after retrieval can leak restricted titles or scores and wastes top-k slots. Filtering before ranking is cleaner for security and relevance. The risk moves to metadata quality, so ingestion validates taxonomy and access values, and permission questions are part of evaluation.

## Tell me about a failure you fixed.

Citation accuracy started at 61.1%. The answers were mostly right, but the model copied the example citation ID from my prompt into unrelated answers. Removing the example raised it to 86.1%. Then I stopped trusting LLM-generated citations and assigned citations in the system from retrieved evidence, which reached 97.2%. The last failure was a visitor registration question where vendor onboarding ranked first; evidence-overlap citation matching fixed it to 100% on this set.

## Why not trust the LLM to cite?

Because evaluation showed it copying examples and citing wrong chunks while answering correctly. Citations are a trust feature, so they should be system-controlled and auditable. My current method is still a heuristic, and at production scale I would add claim-level support checks.

## How does refusal work?

Two layers. A similarity threshold blocks weak retrieval before calling the model. If retrieval passes, the prompt requires the context to directly answer or the model must return the exact refusal. Score alone was not enough because a wrong but related support SLA chunk scored 0.5161 on a restricted incident question.

## How did you choose the threshold?

I started at 0.40. It blocked two answerable questions, so I lowered it to 0.30 and reran the full evaluation. Refusal accuracy reached 100% on this set. The tradeoff is more weak questions reaching the model, so the grounded prompt and refusal set matter more.

## Why local Llama instead of Claude or OpenAI?

The project rule was $0 and no data leaving the machine. Local Llama 3.2 3B met that constraint. It is not equivalent to frontier models. The provider interface means retrieval, permissions, citations, and evaluation stay fixed if a customer chooses Claude, OpenAI, or private inference. I did not test paid adapters because that would break the $0 rule.

## How would you compare Claude, OpenAI, and local for a customer?

Same documents, same permissions, same evaluation questions. Measure retrieval separately from generation, then citation, refusal, latency, tokens, cost, and data policy. I already used that method for Llama 1B vs 3B. The 1B model was about twice as fast but refused correctly far less often, so I chose trust over latency.

## Why exact search instead of a vector index?

At this corpus size exact cosine search is correct, simple, and fast. During pre-flight I found DuckDB vector index persistence was experimental, so I did not depend on it. At larger scale I would use pgvector or an ANN index and measure recall against exact search, latency, and rebuild cost.

## Why DuckDB?

It is a single local file, supports SQL filtering, and fits a prototype with structured metadata plus vectors. It is not my claim for enterprise scale. The design separates storage from retrieval logic so the vector store can change.

## How did chunking affect results?

At 500 characters each document became one chunk. At 300 characters the corpus produced 15 chunks and finer citation precision. Smaller chunks can split context, larger chunks weaken citation specificity, so chunk size belongs in evaluation.

## What metrics matter most?

Permission leaks first, target zero. Then refusal accuracy, citation accuracy, retrieval accuracy, answer quality, latency, tokens, and cost. A fast answer that leaks restricted data or invents evidence is a failure.

## What are the limits?

Synthetic documents, small corpus, local small model, no real authentication, no public hosting. I do not claim production scale or general 100% accuracy. The value is the platform design and measured iteration.

## How would you deploy this for a regulated customer?

Start with one department and bounded corpus. Map taxonomy and access with document owners. Build evaluation questions with subject-matter experts. Pilot with audit logs and feedback. Expand only after permission leaks remain zero and refusal behavior is accepted. Decide cloud vs private inference from data policy, then measure model options on the same set.

## What would you build next?

Authentication and audit logs, incremental indexing, document freshness checks, hybrid keyword and vector retrieval, reranking, claim-level citation checks, and provider adapters. Each change would run through the evaluation set before release.

## What did you learn as a product manager?

Define done before building, measure trust features separately, and do not let a demo answer hide failure categories. The evaluation set changed decisions on threshold, citations, and model choice. Without it, I would have shipped a convincing demo with weak citations.
