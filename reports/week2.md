# Week 2 Report: Harsh Satvi  (HarshSatvi)

Copy this file to `reports/week2.md` and fill it in as you finish each task.
Write it yourself, in your own words. Do not paste AI-written text.
It is about your experience, not about being right. Failed attempts are welcome, and so is "I asked AI to explain X".
A few honest lines per question is enough.


## Setup
- Laptop OS (and WSL or Colab?): macOS (Apple Silicon MacBook Air), no WSL or Colab
- Ollama model I used: not used yet — will add when I do Task 5

## Task 1: Running code safely
1. What I tried first:I filled in check_syntax, classify, and run_code — using compile() to catch Python syntax errors and running the program in a subprocess with time and memory limits.
2. What went wrong or confused me:several Python tests kept failing with "Exception occurred in preexec_fn," but only the ones with a memory limit — the C++ tests passed fine.
3. What I did about it (docs, a friend, AI):with some AI help I found that macOS on Apple Silicon refuses to set a low memory limit (setrlimit), which crashed every Python run, so I wrapped that line in try/except to skip it on Mac.
4. One thing I understand now:how the verdict (OK/CE/RE/TLE/MLE/OLE) is decided from the exit code and signals — and that the MLE test can't pass on my Mac because it needs a real Linux memory limit.

## Task 2: The bug set
1. What I tried first:I wrote check_logic and check_correct, which actually run the entry's code and compare its output to the reference solution instead of trusting what the entry claims.
2. What went wrong or confused me:making a bug that still passes the sample tests but fails on a hidden input — the samples are built to catch the obvious mistakes, so my first ideas kept getting caught by the samples.
3. What I did about it (docs, a friend, AI):I chose bugs that hide past the samples — an off-by-one in binary search, a missing empty-stack check that crashes, and greedy instead of DP for coin change — and verified each by running it against the correct solution.
4. One thing I understand now:why you build the test set before the tutor, and the difference between a logic bug, a crash, a wrong approach, and a correct program that only looks suspicious.

## Task 3: The stress tester
1. What I tried first:wrote stress_test (random inputs, growing slowly from size 1) and shrink (greedy — keep the first smaller version that still fails).
2. What went wrong or confused me:understanding why inputs must start small and grow slowly, and that shrink must restart from the top after each successful cut and only trust still_fails.
3. What I did about it (docs, a friend, AI):followed the docstring steps, then ran it on mentors-04 and my own bug to see it work
4. One thing I understand now:that comparing against a slow brute force on many tiny random inputs finds hidden failing tests automatically — and it even found a different, smaller input for my own bug than I found by hand.

## Task 4: The speed checker
1. What I tried first:wrote measure (time each size 3×, keep the fastest), loglog_slope (fit a line through log-log points to get the growth), and check_speed (predict the time at the biggest input and apply the margin-of-2 verdict).
2. What went wrong or confused me:why you keep the fastest run (not the average), and why short runs under 0.1s must be skipped before fitting the slope.
3. What I did about it (docs, a friend, AI):followed the docstrings, then ran it on mentors-11 and mentors-13 to see the growth detected.
4. One thing I understand now:that doubling the input and watching the time ratio reveals the complexity (×2 = O(n), ×4 = O(n²)), and that exponential code is caught by it simply failing to finish.

## Task 5: The tutor's brain
1. What I tried first:parse_action (extract and validate the JSON from the model), run_agent (the ReAct loop with one retry, the evidence rule, and a fallback plan), and compose_reply (logic first, then syntax fixes, then notes).
2. What went wrong or confused me:the evidence rule (the model can't say "found_bug" unless a tool actually showed a failure) and keeping the reply order right.
3. What I did about it (docs, a friend, AI):followed the docstrings; at one point I pasted a function into the wrong spot and had to move it.
4. One thing I understand now:the model only picks tools and writes one question — the facts come from the tools, which keeps a small model honest.

## Task 6: Measuring the tutor
1. What I tried first:I wrote verify_failing_input (re-runs the code to check the input really breaks it), score_entry (sorts each entry into found / missed / false alarm / quiet), and summarize (the totals as "k of n").
2. What went wrong or confused me:Getting the four boxes right — especially that a bug only counts as "found" when the failing input is actually run and really fails, not just because the tutor said so.
3. What I did about it (docs, a friend, AI):I followed the docstrings and then ran the tools-mode evaluation over the whole bug set to produce the table.
4. One thing I understand now:Detection and false-alarm rate have to be read together — my tutor got 75% detection with 0 false alarms. It missed the overflow bug (mentors-02), which needs big values, and the syntax entries, which need a model to repair first — so those are real weaknesses I can see in my own numbers.
