## Setup
- LLM provider and model: Groq — openai/gpt-oss-120b (and openai/gpt-oss-20b for comparison)
- Embedding model: sentence-transformers/all-MiniLM-L6-v2 (not used yet; Task 3)
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...): T0: 1-2

## Task 0: First LLM call
- Best hallucination caught:
  - Question: "Can Dijkstra handle negative edge weights if there are no negative cycles?"
  - LLM answer: Correctly said "no," but gave a counter-example graph
    (s→a=2, a→b=−5, s→c=1, c→b=2) that does NOT actually make Dijkstra fail —
    vertex b is extracted last and gets the correct distance −3.
  - Correct answer: A real counter-example needs a negative edge into an already-settled
    vertex, e.g. s→a=1, s→b=2, b→a=−2: Dijkstra settles a at 1, but the true distance is 0.
  - Why it went wrong: the model pattern-matched "give a counter-example" and produced a
    plausible-looking graph without ever executing Dijkstra on it to check. Confident, untested reasoning.
- What changing the system prompt did: <fill in after the quick experiment below>
- (Level 3) average latency, tokens per call, temperature experiment: skipped (Level 3)