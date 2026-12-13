# Plain LLM vs RAG


**Summary:** 10 questions. RAG answers with at least one citation: 5/10. Answers citing a source that doesn't exist: 0/10. Answers saying 'not in my notes': 5/10.

## harshcsatvi-01: How can I raise a number to a huge power like 2^1000000000 under a modulus without multiplying it a billion times?

**Reference answer:** Square the base and halve the exponent each step, multiplying into the answer whenever the current bit of the exponent is one. This needs only about log2(power) multiplications, and every step can be reduced modulo m.

### Plain LLM
### The problem in a nutshell
You want to compute  

\[
a^{\,e}\pmod m
\]

where the exponent `e` is astronomically large (e.g. \(e = 10^9\) or even larger).  
Doing `a * a * … * a` a billion times is impossible, but we can exploit two facts:

1. **Modular reduction can be applied after every multiplication** – the intermediate result never needs to exceed `m`.
2. **Exponentiation by squaring (binary exponentiation)** reduces the number of multiplications from `e` to `O(log₂ e)`.

Below is a complete guide: the core algorithm, why it works, a few optimisations, and ready‑to‑copy code in the most common languages.

---

## 1. Binary (fast) modular exponentiation

### 1.1. Idea
Write the exponent in binary:

```
e = (b_k b_{k-1} … b_1 b_0)_2   (each b_i ∈ {0,1})
```

Then  

\[
a^{e}=a^{\sum_{i=0}^{k} b_i 2^{i}}
      =\prod_{i=0}^{k} \bigl(a^{2^{i}}\bigr)^{b_i}
\]

So we only need the powers  

\[
a, a^2, a^{4}, a^{8}, …, a^{2^{k}}
\]

and we multiply together those whose binary digit `b_i` is 1.  
Each step “square” doubles the exponent, and each step “multiply” adds the current power to the answer if the current bit of `e` is 1.

### 1.2. Pseudocode (iterative)

```
function modPow(a, e, m):
    result ← 1               // a^0
    base   ← a mod m         // keep it small

    while e > 0:
        if (e & 1) == 1:          // lowest bit is 1 ?
            result ← (result * base) mod m
        end if
        base ← (base * base) mod m // square for the next bit
        e ← e >> 1                 // shift right → next binary digit
    return result
```

*Complexity*: `O(log₂ e)` multiplications, each followed by a cheap `% m`.  
*Space*: `O(1)` (just a few integer variables).

### 1.3.

### RAG (bm25)
You can compute \(a^{\,2^{1000000000}}\bmod M\) with **binary (fast) exponentiation** instead of multiplying a billion times.  
The idea is to write the exponent in binary and repeatedly square the base, multiplying only when the current binary digit is 1. Each squaring and multiplication is done modulo \(M\), so the numbers never grow too large. Because the exponent has only \(\log_2(2^{1000000000}) = 1{,}000{,}000{,}000\) bits, the algorithm runs in \(O(\log\text{exponent})\) steps, i.e. about a billion operations, but each step is a constant‑time modular multiply, and the loop can be shortened by processing the bits from most‑significant to least‑significant.  

This technique is exactly the same as the one used to raise a matrix to the \(n\)-th power for Fibonacci numbers [S2] and to raise a permutation to the \(k\)-th power [S3]. In code it looks like:

```cpp
long long modPow(long long a, long long exp, long long mod) {
    long long res = 1 % mod;
    a %= mod;
    while (exp > 0) {
        if (exp & 1)               // current bit is 1
            res = (res * a) % mod; // multiply
        a = (a * a) % mod;         // square
        exp >>= 1;                 // shift to next bit
    }
    return res;
}
```

Call `modPow(a, 1LL << 1000000000, M)` (or, more realistically, pass the exponent as a big‑integer) and the function will return the desired result in \(O(\log\text{exponent})\) time without ever performing a billion separate multiplications. [S2][S3]

Sources: [S1] algebra/fft.md, [S2] algebra/binary-exp.md, [S3] algebra/binary-exp.md, [S4] algebra/big-integer.md, [S5] algebra/factoring-exp.md

Citation check: cited=[2, 3] invalid=[] not_found=False

**My verdict:** RAG — same correct method, concise and grounded in binary-exp.md [S2][S3].

---

## harshcsatvi-02: My array never changes but I keep getting asked for the smallest value between two positions. How do I answer each of those instantly after some setup?

**Reference answer:** Precompute the minimum of every block whose length is a power of two, which takes O(n log n). Then any range minimum is the smaller of two overlapping precomputed blocks, answered in constant time. This trick relies on the array staying fixed.

### Plain LLM
**What you need is a *static* Range‑Minimum‑Query (RMQ) data structure.**  
The array never changes, so we can spend time **once** to preprocess it and then answer every “minimum between positions *L* and *R*” in **O(1)** time.

Below are the most common ways to do that, with the one that gives *instant* answers highlighted.

---

## 1. The “instant” solution – Sparse Table

| Phase | Time | Memory |
|-------|------|--------|
| Build | **O(N log N)** | **O(N log N)** |
| Query| **O(1)** | – |

The idea is simple: pre‑compute the minimum for every interval whose length is a power of two.  
Any query interval `[L,R]` can be covered by **two** such power‑of‑two intervals, and the answer is the minimum of the two.

### 1.1. Pre‑processing

```cpp
// C++ (works for any comparable type)
int N;                     // size of the array
vector<int> a;             // the original array (0‑based)
vector<int> lg;            // lg[i] = floor(log2(i))
vector<vector<int>> st;    // st[i][k] = min on interval [i, i+2^k‑1]

void buildSparseTable() {
    lg.assign(N + 1, 0);
    for (int i = 2; i <= N; ++i) lg[i] = lg[i/2] + 1;

    int K = lg[N] + 1;                 // max power of two needed
    st.assign(N, vector<int>(K));

    // k = 0 → intervals of length 1
    for (int i = 0; i < N; ++i) st[i][0] = a[i];

    // build larger intervals
    for (int k = 1; k < K; ++k) {
        for (int i = 0; i + (1<<k) <= N; ++i) {
            st[i][k] = min(st[i][k-1], st[i + (1<<(k-1))][k-1]);
        }
    }
}
```

*Explanation*  

* `lg[i]` lets us compute `⌊log₂ i⌋` in O(1).  
* `st[i][k]` stores the minimum of the segment that starts at `i` and has length `2^

### RAG (bm25)
Build a static **range‑minimum‑query (RMQ)** structure on the array.  
During a one‑time preprocessing step you compute an auxiliary table (for example a sparse‑table) that stores minima for intervals of lengths that are powers of two. The table can be built in \(O(n\log n)\) time and \(O(n\log n)\) memory. After that, any query “minimum on \([l,r]\)” is answered by looking up two pre‑computed entries and taking the smaller of them, which takes \(O(1)\) time — effectively instant [ S3 ][ S5 ].

Sources: [S1] algebra/gray-code.md, [S2] num_methods/binary_search.md, [S3] string/suffix-array.md, [S4] others/maximum_average_segment.md, [S5] data_structures/sqrt-tree.md

Citation check: cited=[3, 5] invalid=[] not_found=False

**My verdict:** Plain LLM — it nailed Sparse Table; RAG's citations were misattributed because BM25 didn't retrieve the real article.

---

## harshcsatvi-03: I need the longest piece of a string that is the same read left to right and right to left, and it has to be fast even for very long strings.

**Reference answer:** Manacher's method finds the longest mirror-symmetric substring in linear time by reusing the lengths of palindromes already found around earlier centers, so it rarely has to recompare characters.

### Plain LLM
## Problem Restatement
You are given a string `s` (it may be very long – think millions of characters).  
You need to find **the longest contiguous substring of `s` that reads the same forward and backward** (i.e., the longest palindromic substring).  
The solution must run in linear time `O(|s|)` and use only linear extra memory.

---

## The optimal solution – **Manacher’s algorithm**  

Manacher’s algorithm (invented by Glenn Manacher in 1975) finds the longest palindromic substring in **Θ(n)** time and **Θ(n)** space, where `n = |s|`.  
It works for both odd‑length and even‑length palindromes in a single pass.

### High‑level idea
1. **Transform the string** so that every palindrome becomes odd‑length.  
   Example: `"abba"` → `"#a#b#b#a#"` (insert a sentinel character, e.g. `#`, between every character and at the ends).  
   After this transformation, any palindrome in the new string has a *center* at an integer index and expands symmetrically.

2. **Maintain a sliding “rightmost palindrome”** while scanning the transformed string from left to right.  
   For each position `i` we keep:
   - `center` – the center of the rightmost palindrome seen so far.
   - `right` – the index just **outside** that palindrome (`right = center + radius[center]`).

3. **Use previously computed information** to skip work:
   - Let `mirror = 2*center - i` be the mirror of `i` with respect to `center`.  
   - If `i < right`, we already know that the palindrome at `mirror` is inside the current rightmost palindrome, so we can set an initial radius for `i` as `min(radius[mirror], right - i)`.  
   - Then we try to **expand** around `i` as far as possible (character by character) to possibly increase the radius.

4. **Update `center` and `right`** whenever the palindrome centered at `i` extends past `right`.

5. The **maximum radius** encountered gives the longest palindrome in the transformed string; map it back to the original string.

Because each character is examined at most a constant number of times, the total work is linear.

---

## Detailed Step‑by‑Step Walk‑through

### 1. Pre‑process the input

```text
original:   a b b a c d d c
insert #:   # a # b # b # a # c # d # d # c #
indices:    0 1 2 3 4 5 6 7 8 9 ...
```

*Why?*  
Even‑length palindromes (like `"abba"`) have no single centre character. By inserting a dummy

### RAG (bm25)
You can solve the problem with **string hashing**.  
First compute a forward hash for the whole string and a reverse‑order hash for the same string; both can be built in \(O(n)\) time.  
Because a hash of a substring can be obtained in \(O(1)\) from the prefix tables, you can compare any substring with its reversed version in constant time — the two hashes are equal only when the substring reads the same left‑to‑right and right‑to‑left [S2].  
With these constant‑time checks you can binary‑search the length of the palindrome for each possible centre (or use a linear scan) and keep the longest one found; the overall running time is \(O(n\log n)\), which is fast even for very long strings [S2].

Sources: [S1] algebra/binary-exp.md, [S2] string/string-hashing.md, [S3] string/main_lorentz.md, [S4] algebra/fibonacci-numbers.md, [S5] algebra/discrete-log.md

Citation check: cited=[2] invalid=[] not_found=False

**My verdict:** Plain LLM — gave optimal O(n) Manacher; RAG gave a slower O(n log n) hashing method because retrieval missed manacher.md.

---

## harshcsatvi-04: What is a rolling hash and why does it let me compare two parts of a string in constant time?

**Reference answer:** A polynomial hash turns a string into a number from a chosen base and modulus. Storing prefix hashes lets you pull out the hash of any substring in O(1), so two substrings match quickly, with only a tiny chance of a false collision.

### Plain LLM
## Rolling hash – the idea in a nutshell  

A **rolling hash** (also called a *rolling checksum*) is a way of turning a string (or any sequence of symbols) into a single integer **hash value** such that:

1. **The hash of a window can be updated in O(1) time when the window slides one position.**  
2. **The hash of any substring can be obtained in O(1) time after a one‑time O(n) preprocessing of the whole string.**

Because the hash of a substring is just an integer, two substrings can be compared by comparing their hash values – a single integer comparison, i.e. **constant time**.  

The trick is that the hash is built from a *linear* (polynomial) combination of the characters, and we keep the powers of the base pre‑computed. This makes subtraction and division (or multiplication by an inverse) enough to “remove” the leftmost character and “add” a new rightmost character.

---

## 1. The classic polynomial rolling hash  

For a string `S = s₀ s₁ … s_{n‑1}` over an alphabet that we map to numbers (e.g. `'a' → 1`, `'b' → 2`, …), pick:

* a **base** `B` (usually a prime like 31, 37, 131, 257 …)  
* a large **modulus** `M` (a 64‑bit unsigned integer, or a 32‑bit prime such as `10⁹+7`).  

The hash of the *prefix* `S[0..i]` (inclusive) is defined as  

\[
H_i = \bigl( s_0 \cdot B^{i} + s_1 \cdot B^{i-1} + \dots + s_i \cdot B^{0} \bigr) \bmod M .
\]

Notice the exponent of `B` **decreases** from left to right – this is the convention that makes the “rolling” step easy.

### 1.1 Pre‑computing prefix hashes and powers  

We compute two arrays in a single linear scan:

| index `i` | `pow[i] = B^i mod M` | `pref[i] = H_i` |
|-----------|----------------------|-----------------|
| 0         | 1                    | `s₀`            |
| 1         | `B`                  | `(s₀·B + s₁) mod M` |
| …         | …                    | …               |

```cpp
// C++ example (64‑bit unsigned, no modulus overflow)
const uint64_t B = 1315423911ULL;   // any odd large constant works
vector<uint64_t> pow(n+1), pref(n+1);
pow[0] = 1;
pref[0] = 0;
for (int i = 0; i < n; ++i) {
    pow[i+1]   = pow[i] * B;                 // overflow is fine, acts as mod 2^64
    pref[i+1] = pref[i] * B + (uint64_t)(S[i]); // same overflow semantics
}


### RAG (bm25)
A **rolling hash** is a polynomial hash that represents a string `s` of length `n` as  

\[
\text{hash}(s)=\sum_{i=0}^{n-1}s[i]\;p^{i}\pmod m,
\]

where `p` and `m` are fixed numbers (often a prime and a large modulus) [S3].  

Because the hash is just an integer, two strings can be compared by comparing their hashes, which takes constant time [S2].  

When we pre‑compute the hash of every prefix of a longer text, the hash of any substring `s[i…j]` can be obtained from two prefix hashes (and a modular inverse or a power‑adjustment) in `O(1)` [S5].  This “rolling” property lets us slide a window over the text and compare each window’s hash to the pattern’s hash in constant time.

Sources: [S1] string/rabin-karp.md, [S2] string/string-hashing.md, [S3] string/string-hashing.md, [S4] string/string-hashing.md, [S5] string/string-hashing.md

Citation check: cited=[3, 2, 5] invalid=[] not_found=False

**My verdict:** Tie / RAG — both correct; RAG cited string-hashing.md and was tighter.

---

## harshcsatvi-05: On a grid where I can step one cell up, down, left or right, how do I find the fewest steps from one cell to another?

**Reference answer:** Treat each cell as a node and explore outward in waves from the start. Because every move costs the same, the first time a cell is reached it is reached by a shortest path, so the exploration gives the minimum number of steps in O(V+E).

### Plain LLM
**Shortest‑path on a 4‑connected grid**

When you can move only to the four orthogonal neighbours (up, down, left, right) and every move costs the same (1 step), the problem of “fewest steps from cell A to cell B” is a classic **un‑weighted shortest‑path** problem.  
The most common and simplest solution is **Breadth‑First Search (BFS)**.  
If the grid has no obstacles, the answer is just the Manhattan distance, but BFS works for any pattern of blocked cells as well.

Below is a complete guide:

---

## 1. When there are **no obstacles**

If every cell is traversable, the minimum number of steps is simply the **Manhattan distance**:

\[
\text{dist}(A,B) = |x_A - x_B| + |y_A - y_B|
\]

*Why?*  
Each step can change either the x‑coordinate **or** the y‑coordinate by exactly 1. To go from \((x_A,y_A)\) to \((x_B,y_B)\) you must change the x‑coordinate \(|x_A-x_B|\) times and the y‑coordinate \(|y_A-y_B|\) times, and you can do those changes in any order. No shorter sequence exists.

**Example (no obstacles)**  

| A = (2,3) | B = (7,1) |
|-----------|-----------|
| \(|2-7| = 5\) | \(|3-1| = 2\) |
| **Manhattan distance = 5 + 2 = 7 steps** |

---

## 2. When there are **obstacles** (blocked cells)

Now you cannot just count coordinates; you must explore the reachable cells. BFS guarantees the first time you reach the target you have used the smallest possible number of steps.

### 2.1. BFS algorithm (grid version)

```
function shortestPath(grid, start, goal):
    # grid is a 2D array: 0 = free, 1 = blocked
    # start, goal are (row, col) tuples
    rows = len(grid)
    cols = len(grid[0])

    # distance matrix, -1 means “unvisited”
    dist = [[-1] * cols for _ in range(rows)]

    queue = deque()
    queue.append(start)
    dist[start.row][start.col] = 0

    # four possible moves
    directions = [(‑1,0), (1,0), (0,‑1), (0,1)]

    while queue:
        r, c = queue.popleft()

        if (r, c) == goal:
            return dist[r][c]          # found the shortest distance

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            # check bounds and that the cell is free and not visited yet
            if 0 <= nr < rows and 0 <= nc < cols \
               and grid[nr][nc] == 0 \
               and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))

    return None   # goal is unreachable
```

### 2.2.

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] combinatorics/inclusion-exclusion.md, [S2] dynamic_programming/profile-dynamics.md, [S3] data_structures/disjoint_set_union.md, [S4] game_theory/sprague-grundy-nim.md, [S5] dynamic_programming/zero_matrix.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM — RAG said 'not in my notes' (retrieval missed BFS); the LLM answered correctly.

---

## harshcsatvi-06: Given a list of jobs where some must happen before others, how can I check whether the ordering requirements contradict themselves?

**Reference answer:** Model the 'before' rules as a directed graph and search it while marking nodes still open on the current path. If the search reaches a node that is still open, there is a back edge and hence a cycle, which means the ordering requirements are impossible to satisfy.

### Plain LLM
**Short answer:**  
Treat the “must‑happen‑before” statements as directed edges of a graph.  
If that graph contains a **cycle**, the requirements contradict each other; if it is **acyclic** you can find a valid ordering (a *topological sort*).

Below is a step‑by‑step guide, two classic algorithms for cycle detection, and a ready‑to‑run Python implementation.

---

## 1. Model the problem as a directed graph

| Concept | What it means in the graph |
|---------|----------------------------|
| Job `A` must happen before job `B` | Directed edge `A → B` |
| All jobs | Vertices (nodes) |
| Contradiction | Existence of a directed cycle (e.g., `A → B → C → A`) |

If you can draw the graph without any directed cycle, the constraints are consistent; otherwise they are contradictory.

---

## 2. Detect a cycle (or produce a topological order)

Two widely used linear‑time methods:

| Method | Idea | When to use |
|--------|------|-------------|
| **Kahn’s algorithm** (BFS‑style) | Repeatedly remove nodes with indegree 0. If you can remove *all* nodes → acyclic; otherwise the remaining nodes form a cycle. | Easy to understand, gives an explicit ordering. |
| **DFS with recursion stack** | Perform a depth‑first search, keep a “currently‑in‑stack” flag. Encountering a node that is already on the stack means a back‑edge → a cycle. | Slightly more compact code, works even if you only need a yes/no answer. |

Both run in **O(V + E)** time and use **O(V + E)** memory.

---

## 3. Kahn’s algorithm in detail

1. **Build adjacency list** `adj[u] = list of v such that u → v`.
2. **Compute indegree** for every vertex (`indeg[v] = number of incoming edges`).
3. Initialise a queue (or stack) with all vertices whose indegree is `0`.
4. Repeatedly:
   * pop a vertex `u`,
   * append `u` to the output order,
   * for each neighbour `v` of `u` decrement `indeg[v]`;
   * if `indeg[v]` becomes `0`, push `v` into the queue.
5. After the loop, if the output order contains **all** vertices → **no contradiction**.  
   If some vertices are left unprocessed → they belong to a cycle → **contradiction**.

### Pseudocode

```text
function hasContradiction(jobs, constraints):
    # jobs: list of job identifiers
    # constraints: list of (pre, post) pairs meaning pre must precede post

    adj   = {job: [] for job in jobs}
    indeg =

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] schedules/schedule_two_machines.md, [S2] algebra/linear-diophantine-equation.md, [S3] schedules/schedule_one_machine.md, [S4] geometry/segments-intersection.md, [S5] data_structures/segment_tree.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM — RAG refused (retrieved scheduling); the LLM gave a correct DFS/Kahn answer.

---

## harshcsatvi-07: In 0/1 knapsack I can get the best total value, but how do I also figure out which specific items made up that best choice?

**Reference answer:** After filling the value table, walk backwards from the final cell: at each item, if the best value changed when that item became available, the item was taken, so subtract its weight and continue; otherwise skip it. This rebuilds the chosen set.

### Plain LLM
Below is a **step‑by‑step guide** that shows how to turn the classic DP solution for the 0/1 knapsack problem (which gives you only the maximum value) into a routine that also tells you **exactly which items** belong to that optimal solution.

---

## 1. Recap: The DP formulation

Assume we have  

| Item `i` | weight `w[i]` | value `v[i]` |
|----------|---------------|--------------|
| 1 … n    |               |              |

and a knapsack capacity `W`.

The usual DP table `dp[i][c]` (or `dp[i][c]` in 0‑based indexing) stores:

```
dp[i][c] = maximum value achievable using the first i items (1…i)
           with a capacity limit of c.
```

Transition:

```
if w[i] > c:               # item i does not fit
    dp[i][c] = dp[i-1][c]
else:                      # we may take it or leave it
    dp[i][c] = max(dp[i-1][c],               # skip i
                   dp[i-1][c-w[i]] + v[i])   # take i
```

The answer you already have is `dp[n][W]`.

---

## 2. How to recover the chosen items

### 2.1. The “back‑track” method (no extra memory)

The DP table already contains enough information to reconstruct the solution.  
Start from the bottom‑right cell (`i = n`, `c = W`) and walk **backwards**:

```
chosen = []
i = n
c = W
while i > 0:
    # If the value came from the "skip" branch, the item was NOT taken.
    if dp[i][c] == dp[i-1][c]:
        i -= 1                     # just move to the previous row
    else:
        # The value came from the "take" branch → item i is part of the optimal set
        chosen.append(i)           # store the index (or the item itself)
        c -= w[i]                  # reduce remaining capacity
        i -= 1
```

When the loop ends, `chosen` holds the indices of the items **in reverse order** (because we walked from the end). Reverse it if you need the original order.

**Why does this work?**  
If `dp[i][c]` equals `dp[i‑1][c]`, the optimal solution for capacity `c` does **not** use item `i`.  
Otherwise the optimal solution must have taken item `i`, because the only other way to reach a larger value is `dp[i‑1][c‑w[i]] + v[i]`.

### 2.2. Storing a separate “decision” table (optional but clearer)

If you prefer not to compare values (or you are using a space‑optimised 1‑D DP where the comparison becomes ambiguous), you can keep a

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] dynamic_programming/knapsack.md, [S2] dynamic_programming/knapsack.md, [S3] dynamic_programming/knapsack.md, [S4] dynamic_programming/knapsack.md, [S5] dynamic_programming/knapsack.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM — RAG had the right article but still refused (retrieved chunks lacked the reconstruction detail).

---

## harshcsatvi-08: I need to compute n choose k modulo a prime for thousands of different n and k values. What is an efficient approach?

**Reference answer:** Precompute all factorials and their modular inverses up to the largest n. Then each n-choose-k is the factorial of n times the inverse factorials of k and n minus k, all modulo the prime, giving O(1) per query after linear preprocessing.

### Plain LLM
**Computing \(\displaystyle {n\choose k}\pmod p\) for many queries**  
*(\(p\) is a prime, thousands of \((n,k)\) pairs, possibly with large \(n\) and \(k\))*  

Below is a step‑by‑step “tool‑kit” you can mix‑and‑match depending on the size of the inputs and the amount of memory you are willing to spend.

---

## 1. The basic formula (when \(0\le k\le n < p\))

\[
{n\choose k}\equiv
\frac{n!}{k!\,(n-k)!}\pmod p .
\]

Because \(p\) is prime we can replace division by multiplication with a modular inverse:

\[
\frac{1}{x}\pmod p \;=\; x^{p-2}\pmod p \qquad\text{(Fermat’s little theorem)}.
\]

So if we have the factorials \(0!\dots n!\) **and** the modular inverses of all factorials, each query is answered in **\(O(1)\)** time:

\[
{n\choose k}\equiv
\text{fac}[n]\;\times\;\text{ifac}[k]\;\times\;\text{ifac}[n-k]\pmod p .
\]

### 1.1 Pre‑computation (the “factorial table”)

```text
fac[0] = 1
for i = 1 … Nmax:   fac[i] = fac[i‑1] * i % p

ifac[Nmax] = fac[Nmax]^(p‑2) % p          // one modular exponentiation
for i = Nmax‑1 … 0:   ifac[i] = ifac[i+1] * (i+1) % p
```

* `Nmax` = the largest `n` that ever appears **and** satisfies `n < p`.  
* Time: `O(Nmax)` for the whole table, plus one `O(log p)` exponentiation.  
* Memory: `2·(Nmax+1)` integers (≈ 8 bytes each in C++ → ~16 Nmax bytes).

**Result:** each query is `O(1)`.

---

## 2. When `n` (or `k`) can be **≥ p**  

If any query has `n ≥ p`, the simple factorial table above is no longer enough because factorials modulo a prime become zero after `p`. Two classic tools handle this situation:

| Situation | Technique | Complexity |
|-----------|-----------|------------|
| `n` and `k` are **moderately larger** than `p` (e.g., up to a few × `p`) | **Lucas theorem

### RAG (bm25)
Pre‑compute the factorials modulo the prime \(p\) once, then answer each query with only a few modular multiplications.

1. Compute  

\[
\text{fact}[i]=i!\pmod p\qquad(i=0\ldots N)
\]

in \(O(N)\) time, where \(N\) is the largest \(n\) you will see.  
2. Compute the modular inverses of all factorials (or compute them on the fly) also in \(O(N)\) time.  
3. For any pair \((n,k)\) the binomial coefficient is  

\[
\binom nk \equiv \text{fact}[n]\;\times\;\text{invFact}[k]\;\times\;\text{invFact}[n-k]\pmod p .
\]

Each query is then \(O(1)\) [ S3 ].

If some \(n\) can be larger than the prime \(p\), first reduce the problem with Lucas’s theorem: write \(n\) and \(k\) in base‑\(p\) and combine the small‑range coefficients \(\binom{x_i}{y_i}\) using the same pre‑computed tables. This gives a total cost of \(O(p+\log_p n)\) per query, still very fast for many queries [ S5 ].

Sources: [S1] combinatorics/binomial-coefficients.md, [S2] algebra/fft.md, [S3] combinatorics/binomial-coefficients.md, [S4] algebra/montgomery_multiplication.md, [S5] combinatorics/binomial-coefficients.md

Citation check: cited=[3, 5] invalid=[] not_found=False

**My verdict:** RAG as good or better — cited binomial-coefficients.md and added Lucas' theorem.

---

## harshcsatvi-09: How many whole numbers below n have no common divisor with n other than one, and how is that quantity calculated?

**Reference answer:** That quantity is Euler's totient of n. Factorize n and multiply n by one minus one over p for each distinct prime p dividing it. A single value takes about O(sqrt n), and all values up to a limit can be found together with a sieve.

### Plain LLM
**Answer**

The quantity you are asking for is **Euler’s totient function**, usually denoted \(\displaystyle \varphi(n)\).

\[
\varphi(n)=\#\{\,k\in\mathbb Z \mid 1\le k < n,\; \gcd(k,n)=1\,\}
\]

In words: it counts the whole (positive) numbers **strictly less than** \(n\) that are *coprime* to \(n\) (i.e., have no common divisor with \(n\) except \(1\)).

---

## 1. Why the formula works  

If you factor \(n\) into its distinct prime factors  

\[
n = p_{1}^{a_{1}}\,p_{2}^{a_{2}}\cdots p_{r}^{a_{r}},
\]

any integer \(k\) that shares a divisor with \(n\) must be divisible by at least one of the primes \(p_{1},p_{2},\dots ,p_{r}\).  
Counting the numbers **not** divisible by any of those primes is a classic inclusion‑exclusion problem, and it leads to the compact product formula

\[
\boxed{\displaystyle 
\varphi(n)=n\prod_{p\mid n}\Bigl(1-\frac1p\Bigr)
}
\]

where the product runs over the *distinct* primes \(p\) that divide \(n\).

---

## 2. Derivation via inclusion–exclusion (optional)

Let  

* \(A_{p}\) = set of integers \(k\) with \(1\le k < n\) that are divisible by a particular prime \(p\mid n\).

\(|A_{p}| = \big\lfloor\frac{n-1}{p}\big\rfloor = \frac{n}{p}\) (exact because \(p\mid n\)).  

For two distinct primes \(p,q\mid n\),

\(|A_{p}\cap A_{q}| = \frac{n}{pq}\),

and similarly for any subset \(S\) of the prime divisors,

\[
\Bigl|\bigcap_{p\in S} A_{p}\Bigr| = \frac{n}{\prod_{p\in S}p}.
\]

Applying inclusion–exclusion:

\[
\begin{aligned}
\varphi(n) &= n- \sum_{p\mid n}\frac{n}{p}
            + \sum_{p<q\mid n}\frac{n}{pq}
            - \sum_{p<q<r\mid n}\frac{n}{pqr}
            +\cdots \\[4pt]
          &= n\Bigl(1-\sum_{p\mid n}\frac1p
                     +\sum_{p<q\mid n}\frac1{pq}
                     -\cdots\Bigr)\\[4pt]
          &= n\prod_{p\mid n}\Bigl(1-\frac1p\Bigr).
\end{aligned}
\]



### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] algebra/euclid-algorithm.md, [S2] geometry/tangents-to-two-circles.md, [S3] algebra/primality_tests.md, [S4] graph/min_cost_flow.md, [S5] algebra/euclid-algorithm.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM — RAG refused (missed phi-function.md); the LLM answered correctly.

---

## harshcsatvi-10: I have a quantity that rises to a single peak and then falls. How do I locate that peak without testing every possible point?

**Reference answer:** Repeatedly cut the interval into three parts and drop the outer third that cannot hold the peak, narrowing the range toward the maximum. Each round shrinks the search window by a third, so it converges in a logarithmic number of evaluations.

### Plain LLM
**Finding the maximum of a single‑peaked (unimodal) sequence without scanning every element**  

When a function (or a discrete list) *strictly* increases, reaches one highest point, and then strictly decreases, it is called **unimodal**.  
Because the values on the left of the peak are always smaller than the values on the right, we can discard half of the search space at each step – exactly the idea behind binary‑type searches.

Below are the most common techniques, their intuition, and ready‑to‑use code snippets.

---

## 1.  Discrete (array / list) case – **Binary‑style “peak‑finding”**

### 1.1  Why binary works

Consider an index `mid`. Look at its two neighbours:

```
          mid-1   mid   mid+1
          ...   a[mid-1] a[mid] a[mid+1] ...
```

* If `a[mid] < a[mid+1]` the slope is **upward** → the peak must be **to the right** (including `mid+1`).  
* If `a[mid] > a[mid+1]` the slope is **downward** → the peak is **to the left** (including `mid`).  

Because the sequence is unimodal, one of those two cases is always true, and we can safely discard the opposite half.

### 1.2  Algorithm (O(log n) time, O(1) space)

```python
def find_peak_unimodal(arr):
    """
    arr : list of numbers that strictly increase then strictly decrease
    returns the index of the maximum element
    """
    lo, hi = 0, len(arr) - 1          # inclusive bounds

    while lo < hi:                    # stop when lo == hi
        mid = (lo + hi) // 2

        # compare mid with its right neighbour (mid+1 is always safe because hi > lo)
        if arr[mid] < arr[mid + 1]:
            # we are on the rising slope → peak is to the right
            lo = mid + 1
        else:
            # we are on the falling slope (or at the peak) → keep mid
            hi = mid

    return lo                         # or hi – they are equal
```

*Complexity*:  
- **Time** – each iteration halves the interval → `O(log n)`.  
- **Space** – only a few integer variables → `O(1)`.

### 1.3  Variations & safety checks

| Situation                              | Change needed |
|----------------------------------------|---------------|
| **Plateau at the top** (e.g., `… 5,5,5 …`) | Use `<=` / `>=` in the comparison, or return any index inside the plateau. |
| **Array may not be strictly unimodal** | First verify monotonicity, or fall back to a linear scan if the test fails. |
| **Very large data stored on disk**     | The same algorithm works; just make sure each random access is cheap (e.g., memory‑mapped file). |

---

## 2.  Continuous (real‑valued) case – **Ternary (or golden‑section)

### RAG (bm25)
I couldn't find this in my notes.

Sources: [S1] geometry/point-location.md, [S2] graph/stoer_wagner_mincut.md, [S3] geometry/halfplane-intersection.md, [S4] algebra/sieve-of-eratosthenes.md, [S5] geometry/segments-intersection.md

Citation check: cited=[] invalid=[] not_found=True

**My verdict:** Plain LLM — RAG refused (retrieved geometry); the LLM answered correctly.

---
