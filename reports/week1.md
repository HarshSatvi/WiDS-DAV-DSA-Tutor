# Week 1 Report: Harsh Satvi

## Setup
- LLM provider and model: Groq — openai/gpt-oss-120b (and openai/gpt-oss-20b for comparison)
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Levels completed per task: T0: 1-2, T1: 1-2-3, T2: 1-2-3, T3: 1-2-3, T4: 1-2-3, T5: 1-2

## Task 0: First LLM call
- Best hallucination caught:
  - Question: "Can Dijkstra handle negative edge weights if there are no negative cycles?"
  - LLM answer: Correctly said "no," but gave a counter-example graph
    (s→a=2, a→b=−5, s→c=1, c→b=2) that does NOT actually make Dijkstra fail —
    vertex b is extracted last and gets the correct distance −3.
  - Correct answer: A real counter-example needs a negative edge into an already-settled
    vertex, e.g. s→a=1, s→b=2, b→a=−2: Dijkstra settles a at 1, but the true distance is 0.
  - Why it went wrong: the model pattern-matched "give a counter-example" and produced a
    plausible-looking graph without ever executing Dijkstra on it. Confident, untested reasoning.
- What changing the system prompt did: Same question and model, but the system prompt changed
  tone, length and format completely (a tight 5-sentence beginner answer vs. a long pirate-themed
  write-up), while the facts — two indices, O(n) time, O(1) space — stayed identical.
- (Level 3) skipped.

## Task 1: Corpus and chunking
| | fixed-size | heading-based |
|---|---|---|
| chunks | 1858 | 1124 |
| min / median / max size | 108 / 1000 / 1000 | 62 / 1193 / 7061 |

- A badly cut fixed-size chunk and why it would hurt search: the fixed chunker cuts blindly every
  1000 characters, so chunks begin and end mid-sentence (and sometimes mid-code-block). A chunk that
  starts "...hence the distance is final, so we extract" carries no topic words at its head and splits
  one idea across two chunks, so neither keyword nor meaning search can match it reliably.
- One design decision I made and why: I dropped "Practice Problems"/"References" sections as noise
  (just link lists), merged sections under 300 chars into their neighbour, and split sections over
  2500 chars between paragraphs (never inside a code block). This keeps each chunk to roughly one
  coherent idea with enough context to be findable — median ~1200 chars vs the fixed chunker's 1000.

## Task 2: BM25
- Worked example (scores for "negative weights"): BM25 ranks bellman_ford.md highest because
  "negative" is a rare word (high idf) that appears there repeatedly, while long docs are down-weighted.
- Queries where BM25 worked / failed: BM25 wins on exact word overlap ("negative weights" → Bellman-Ford).
  It fails when the question uses plain English with no technical term — "order tasks by dependency"
  (topological sort) and "paint nodes two colours" (bipartite) share no words with the right article.
- (Level 3) defaults k1=1.5, b=0.75 used; see eval numbers below.

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| "paint nodes two colours" (bipartite, mentors-10) | no | yes |
| "cheapest roads connecting cities" (MST, mentors-08) | partly | no |
| "order tasks by dependency" (topo sort, mentors-06) | no | no (matched scheduling) |

- When does each win: BM25 wins on exact keyword overlap. Embeddings win when the question describes
  a concept in different words than the notes. But embeddings can be fooled when a wrong topic *sounds*
  similar — "order tasks" pulled scheduling articles instead of topological sort.

## Task 4: Benchmark and evaluation
**All questions (mentors' set, 10 questions, 1124 chunks):**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.38 | 0.62 | 0.65 | 0.78 | 0.63 |
| dense | 0.50 | 0.63 | 0.72 | 0.77 | 0.72 |

**My 10 questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.20 | 0.40 | 0.40 | 0.50 | 0.31 |
| dense | 0.40 | 0.60 | 0.60 | 0.60 | 0.50 |
| hybrid | 0.30 | 0.30 | 0.30 | 0.60 | 0.34 |

My set is harder (6 of 10 describe the problem without naming the algorithm), so absolute recall is
lower — but the dense-over-BM25 gap is *bigger* here (MRR 0.50 vs 0.31), which is the main lesson:
embeddings matter most exactly when users don't use textbook words.

**(Level 3) Hybrid (RRF) measured — all 20 questions (mentors + mine):**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.29 | 0.51 | 0.53 | 0.64 | 0.47 |
| dense | 0.45 | 0.62 | 0.66 | 0.68 | 0.61 |
| hybrid | 0.40 | 0.43 | 0.47 | 0.72 | 0.53 |

Hybrid did NOT beat dense at the top (lower recall@1–5 and MRR) but gave the best recall@10 (0.72).
Reciprocal-rank fusion of a strong retriever (dense) with a much weaker one (BM25) lets BM25's noisy
top ranks dilute dense's good ones near the top, while the combined candidate pool catches more gold
docs deeper in the list. Lesson: hybrid helps only when the two retrievers are of comparable quality;
here BM25 is too weak on plain-English questions, so fusion trades top-rank precision for deeper recall.
A reranker (Week 3) would be the better fix than naive fusion.

**5 failures analyzed:**
1. mentors-01 (shortest path, negative cost): both retrievers find bellman_ford.md but miss the second
   gold doc dijkstra.md — several chunks from one article crowd out the other. (multi-gold)
2. harshcsatvi-06 (job ordering): BM25 matched DP/diophantine articles; embeddings matched schedules/*
   because "order jobs" sounds like scheduling. (vocabulary mismatch + semantic drift)
3. harshcsatvi-03 (longest palindrome): both missed manacher.md; embeddings pulled main_lorentz.md,
   another palindrome-ish string algorithm. (semantic distractor)
4. mentors-08 / harshcsatvi-05 (grid shortest steps): BM25 found nothing relevant; embeddings matched
   zero_matrix (a grid DP) — "grid" dominated the meaning. (semantic distractor)
5. harshcsatvi-09 (coprime count / totient): BM25 matched euclid & primality; both missed phi-function.md.
   (vocabulary mismatch — "no common divisor" never says "totient")

(Level 3) failure categories: vocabulary-mismatch, multi-gold, and semantic-distractor (dense pulling a
wrong-but-similar topic). Recommendation: dense is the best single retriever (MRR 0.61 on all 20). Naive
BM25+dense fusion did not improve top-rank quality here — it only helped recall@10 — so the better next
step is a reranker over dense's candidates (Week 3) rather than RRF with a weak BM25.

## Task 5: RAG with citations
- Summary line: 10 questions. RAG cited a real source: 5/10. Fake citations: 0/10. "Not in my notes": 5/10. (Retriever: BM25.)
- RAG clearly better: harshcsatvi-01 (binary exponentiation). RAG gave the same correct method as the
  plain LLM but concise and grounded in binary-exp.md [S2][S3], so the answer is checkable.
- Plain LLM better or equal: harshcsatvi-05 (BFS on a grid). RAG said "not in my notes" because BM25
  never retrieved breadth-first-search.md, yet the plain LLM answered correctly from its own knowledge.
  RAG lost at the retrieval step, not the reasoning step.
- RAG failed: harshcsatvi-03 (Manacher). RAG didn't refuse — it confidently gave a slower O(n log n)
  hashing solution because it retrieved string-hashing.md instead of manacher.md. Wrong retrieval →
  worse (though not incorrect) answer.
- (Level 3) refusal rate: 5/10 refused; citation faithfulness 5/5 (every answered question cited only
  real sources, 0 invented). Insight: answer quality is capped by retrieval — half the misses would
  likely be fixed by switching to the dense retriever, which had higher recall.

## Reflection
- The most surprising thing this week: how confidently the plain LLM is wrong in a way that *looks*
  right (the Dijkstra counter-example), and that a RAG system's honesty (0 fake citations, refusing
  when unsure) matters as much as its answers. A RAG system is only as good as its retrieval.
- Also surprising: hybrid (RRF) did not beat dense at the top — fusing a strong and a weak retriever
  can hurt precision near the top while only helping deep recall.
- What still feels fuzzy: when exactly hybrid beats a single retriever, and how to tune k1/b.
- 3 questions for my mentor:
  1. For multi-gold questions, should recall give partial credit, or is one gold doc enough?
  2. When embeddings drift to a similar-sounding topic, does a reranker fix that (Week 3)?
  3. Is MRR or Recall@5 the better headline metric for a tutor?