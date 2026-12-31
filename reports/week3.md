# Week 3 report

| | |
|---|---|
| Name | Harsh Satvi |
| Roll number | 25B2492 |
| GitHub name | HarshSatvi |
| Laptop | macOS, Apple Silicon MacBook Air |
| Model, if you used one | Groq (not used for the graded runs; ran in no-model mode) |

## Task 1: Better search

### Question 1

Which question made your two Week 1 searches disagree? Why do you think each search ranked the pages the way it did? (no marks)

When a question is worded in everyday language instead of the article's exact terms, my two searches disagreed. The meaning (dense) search found the right page but the keyword (bm25) search ranked it low. I think this is because keyword search only rewards pages that share the same words, while the meaning search matches the idea even when the words differ.

### Question 2

What did you set `HOW_MANY` to, and why? Use the scores and the seconds per question from your own table. If the numbers were too close to call, how did you decide? (2 marks)

I set HOW_MANY to 10. In my own table it had both the best accuracy (right page in the top 5 = 0.68) and the lowest time (0.10 seconds per question). Larger values were slower and slightly worse (20 → 0.65, 30 → 0.66, 50 → 0.62). My guess is that the merge already puts the strongest chunks first, so feeding the second-look model more candidates mostly gives it more wrong options to choose from. So 10 was an easy pick — it won on both accuracy and speed.

### Question 3

We join the lists by position. Another way is to squeeze both sets of scores into the range 0 to 1 and add them. What could go wrong with that if one chunk has a much higher keyword score than all the others? (1 mark)

If you squeeze both score sets into 0–1 and add them, one chunk with a very high keyword score would dominate everything — its normalised score of about 1 would swamp all the meaning scores, so the combined ranking would basically just copy the keyword result and ignore the meaning search. Joining by position (RRF) avoids this, because the most any single list can give a chunk is 1/(k+1) no matter how extreme its raw score, so one outlier can't take over.

### Question 4

Why do we search first and only then take the second look, when we could skip the search and give the second look every chunk? Use your own seconds per question to work out roughly how long all 1,100 chunks would take. (1 mark)

The second look is the slow part — about 0.10s for 10 chunks, so roughly 0.01s per chunk. Running it on all ~1,100 chunks would take about 1,100 × 0.01 ≈ 11 seconds per question, which is far too slow for a tutor. So the fast searches filter down to a small set of likely candidates first, and the slow, careful model only re-ranks those few.

## Task 2: What kind of doubt is it?

### Question 1

Which two versions of your sorter did you compare, and what happened to the numbers? Which one did you keep, and why? (2 marks)

I compared two orderings of my rules. In version 1, too_slow came before recursion_or_pointers; in version 2, I moved recursion_or_pointers earlier to try to catch doubts like "my recursion is slow." Both versions scored the same on the mentors' doubts (14 of 30) and 5 of 5 on my own, so the reorder didn't actually improve anything. I kept the original (simpler) order, since there was no reason to complicate it. The real lesson is that words like "stack," "recursion," and "slow" are ambiguous, so no single rule order gets everything right.

### Question 2

When the model's reply can't be read, we go straight to the rules. We could have kept asking the model until it gave a valid name. What do we gain by not doing that, and what do we lose? (1 mark)

When the model's reply can't be read, falling straight back to the rules means we always get a fast, predictable answer and never get stuck re-asking the model. What we lose is that the model might have given a valid answer on a second try, and the rules are simpler, so they often just guess the common default (fails_hidden_test).

### Question 3

Suppose the model gets a few more doubts right than your rules do. Why might you still choose the rules? Which of your 5 doubts shows where the rules would let you down? (1 mark)

I might still prefer the rules even if the model were a bit more accurate, because the rules are instant, free, need no model or internet, and always give the same answer. The doubt that shows where the rules fall down is my tricky one, HarshSatvi-04, which describes the problem in everyday words with no obvious keyword, so the rules would lean on the default while a model could read the meaning.

## Task 3: Hints, not answers

### Question 1

What nudge, idea and plan did you write by hand for `mentors-04`? How did you make sure the nudge doesn't say too much? (no marks, but question 4 uses them)

I wrote three hints for the greedy-coins bug. Nudge: "Try your method by hand on coins 1, 3, 4 with a target of 6 — how many coins does it use, and could you do it in fewer?" Idea: "Always grabbing the biggest coin that fits isn't optimal for every coin set." Plan: "Work out the fewest coins for every amount from 0 up to the target, reusing the answers for the smaller amounts." I made sure the nudge doesn't say too much by checking it never names a line to change or what to change it to — it only asks them to trace an example.

### Question 2

What rule did you add to the check, and why that one? How many bad hints and good hints did the check stop before and after, how did it do on your 4 new hints, and which bad hint still gets through? (2 marks)

I added a rule that blocks any hint naming a specific code token or library function: long long, bisect, len(, and stack and. Before the rule my check stopped 10 of 15 bad hints and wrongly stopped 2 of 15 good ones; after, it stopped 14 of 15 bad hints with the good number unchanged at 2 of 15. On my four new hints it got all four right — the two bad ones ("use bisect_left", "check len(stack)") were stopped and the two good ones were sent. The one bad hint that still gets through is "What would happen if cur started where best starts?", because it gives the fix by naming variables rather than code tokens, which a keyword rule can't catch.

### Question 3

The model never sees the correct code for steps 1 to 3. How can that make its hints worse, and why do we accept that? (1 mark)

Because the model never sees the correct code at steps 1–3, it has to guess at the real bug, so its hints can be vaguer or occasionally point in a slightly wrong direction. We accept that because a model that cannot see the answer cannot leak it — keeping the correct code out of the prompt is the simplest, most reliable guarantee that the early hints won't give the solution away.

### Question 4

Why is the check stricter at step 1 than at step 3? What would happen if your handwritten plan were checked by the step 1 rules? (1 mark)

Step 1 is stricter because a nudge should only make the student look at their own code, so it also bans code symbols and fix-words and requires a question mark. Step 3 is meant to describe the whole approach, so those bans are lifted. If my handwritten step-3 plan were checked by the step-1 rules it would be blocked, because it explains the method in several sentences and isn't a single question.

## Task 4: What actually helped?

### Your guesses

Fill this in before you run anything.

| Switched off | What I think will happen |
|---|---|
| Joined search (words only) | A bit worse — words-only search finds the right page less often than using both together. |
| The second look | Little or no change — in Task 1 it only raised accuracy from 0.65 to 0.68. |
| The doubt sorter | A bit slower or finds slightly fewer problems, since the tool order is no longer tailored to the doubt. |
| The hint check | More bad hints get through and fewer good ones are stopped — it is the only leak guard. |

### Your results

| Version | Right page in the top 5 | Problems found | Average seconds to find one | Bad hints let through | Good hints stopped |
|---|---|---|---|---|---|
| Everything on | 0.68 | 10 of 11 | 5.3 | 1 of 15 | 2 of 15 |
| Without joined search | 0.56 | same | same | same | same |
| Without the second look | 0.61 | same | same | same | same |
| Without the sorter | same | 10 of 11 | 7.7 | same | same |
| Without the hint check | same | same | same | 15 of 15 | 0 of 15 |

Which laptop and settings did you use, and how many examples is each number based on? If any row came from the mentors' saved results, which one? (1 mark)

I ran everything on my macOS Apple Silicon MacBook Air, all my own runs (no --saved). The search numbers are from 40 questions with HOW_MANY = 10; the sorter numbers from 13 programs (11 of them with a real problem); the hint numbers from 30 labelled hints.

### Question 1

Which part helped the most and which helped the least? Which number tells you that, for each? (1 mark)

The hint check helped the most: without it, bad hints let through jumped from 1 of 15 to 15 of 15, so it is the only thing stopping the tutor from leaking the answer. The doubt sorter helped the least: turning it off did not change how many problems were found (10 of 11 either way), it only made the tutor slower (5.3s to 7.7s per problem).

### Question 2

Which result was furthest from your guess? What do you think explains it? (1 mark)

The hint check was furthest from my guess. I expected more bad hints to get through, but in fact every single one did (15 of 15). It is a bigger effect than I thought because the hint check is the only guard — nothing else filters the hints, so with it switched off there is no protection at all.

### Question 3

We started with everything on and switched off one part at a time. We could have started with nothing and added parts one by one. Would the second look seem as useful if you added it before joined search? Why, or why not? (1 mark)

The second look would probably look more useful if I added it before joined search, because on a weaker starting point (words only) there is more room to improve, so its gain would be larger. Switching parts off from "everything on" measures what a part adds when all the others are already present, which can differ from how useful it looks when added first. So the order you add things in changes how valuable each one appears.

### Question 4

If you could keep only two of the four parts, which two would you keep, and what would the student lose? (1 mark)

I would keep the hint check and joined search. The hint check is essential for safety, because without it the tutor leaks the answer on every bad hint. Joined search gave the biggest boost to finding the right page (0.68 versus 0.56 without it). The student would lose a little search accuracy (no second look, 0.68 to 0.61) and some speed (no sorter, 5.3s to 7.7s), but would still get safe hints and good-enough pages.

## Looking back at the week

What went wrong or confused you the most this week, and what did you do about it? (no marks, but it helps us fix the course)

The part that confused me most was getting the whole-word matching right in the doubt sorter, so that "tle" didn't match inside "little" and so each rule only fired on real keywords. I used AI to understand how word boundaries work in a regular expression, then tested it on my own doubts until it behaved. Reading my own numbers in each task, instead of guessing, also took some getting used to.