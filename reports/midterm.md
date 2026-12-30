# Midterm report

Name:Harsh Satvi
Roll number:25B2492
Improvement option (A, B, C or D):none of A–D, I improved big_values_test instead

<!-- About one page in total, in your own words. Mentioning that AI helped you understand something is fine. -->

## 1. How my tutor answered one doubt
I gave my tutor a hidden doubt (hidden-03) where the code crashes. It ran the code on the sample input, saw it end with a runtime error (IndexError) when the answer should have been -1, and replied by pointing me to the error line with a question, without telling me the fix. Here is the reply:

What I found:
On the sample input
3 5
1 2 4
the expected output is '-1', but your code ended with RE: line 10: IndexError: list index out of range.

A question to think about:
Look at the error and the line it points to. What values do the variables on that line have for this input?

## 2. My improvement and its numbers
My tutor missed overflow bugs because the stress test only tried small inputs. I wrote big_values_test to try the largest allowed numbers. Before: 12 of 16 found (75%). After: 13 of 16 (81%). The overflow bug mentors-02 went from missed to found.


## 3. One failure I could not fix

On the hidden doubts, hidden-10 was a syntax-and-logic entry: the code does not compile. In tools mode there is no model to repair the syntax, so the code never runs and the logic bug stays hidden. My tutor could only name the syntax line, not the real bug underneath.

## 4. What I would try next
I would make agent mode work better. When I ran it with Groq, it did worse than tools mode (4 of 8 vs 7 of 8), leaked 2 answers, and hit some 400 tool-choice errors. I would fix that model/tool-choice error or use a different model so the agent beats plain tools, especially on syntax entries like hidden-10, and measure it by running both modes on the same 10 doubts and comparing how many bugs each finds and how many answers it leaks.

