---
title: "Semiring Frameworks and Algorithms for Shortest-Distance Problems"
authors: "Mehryar Mohri"
year: 2002
venue: "Journal of Automata, Languages and Combinatorics 7(3):321-350"
doi_url: "https://cs.nyu.edu/~mohri/pub/jalc.pdf"
---

# Semiring Frameworks and Algorithms for Shortest-Distance Problems

Reading status: PARTIAL READ under a 17:25 hard stop. Pages read so far: printed pp.1-10 (images page-000..page-009) of 30. Metadata resolution by title failed; open copy downloaded from the author's NYU page.

## One-Sentence Summary
General semiring framework for single-source shortest-distance problems (k-closed semirings, generic relaxation algorithm) plus a pointer to the all-pairs framework (closed semirings; Floyd-Warshall / Gauss-Jordan generalizations from Lehmann [25]) with cubic cost. *(p.1-2, p.6)*

## Notes by page
- Shortest distance from p to q = (+)-sum over all paths of the (x)-product of edge weights; for some semirings no single path attains it. *(p.1-2)*
- All-pairs shortest distance = the "algebraic path problem", studied from Kleene onward; "The axioms of the closed semirings presented by some of these authors were not correct [42, 7, 3, 2]. These inaccuracies were corrected by Daniel Lehmann who also provided a general semiring framework including non-idempotent semirings [25]." Algorithms in that framework generalize Floyd-Warshall or Gauss-Jordan elimination. *(p.2)*
- Definition 1 semiring (K,(+),(x),0,1): commutative monoid under (+), monoid under (x), distributivity both sides, 0 annihilates. Boolean and tropical (R+ u inf, min, +, inf, 0) examples. *(p.3)*
- Commutative semiring: (x) commutative. *(p.3)*
- Definition 2 idempotent (a+a=a). Lemma 1: in idempotent semiring a <= b iff a (+) b = a is a partial order (natural order). Definition 3 negative (1 <= 0) / positive. Definition 4 monotonic. Lemma 2: idempotent semiring with natural order is negative and monotonic. *(p.4)*
- Proposition 1: negative idempotent monotonic order coincides with natural order. Definition 5 bounded: 1 (+) a = 1 for all a. Lemma 3: bounded implies idempotent. *(p.5)*
- **Definition 6 k-closed:** for all a, (+)_{n=0}^{k+1} a^n = (+)_{n=0}^{k} a^n. k = 0 coincides with boundedness for commutative semirings. Footnote: locally closed semirings [13,14] include k-closed. *(p.5)*
- Lemma 4: k-closed implies (+)_{n=0}^{l} a^n = (+)_{n=0}^{k} a^n for all l > k. *(p.6)*
- **Definition 7 closed semiring:** for all a the infinite sum (+)_{n=0}^{inf} a^n is well-defined and in K; associativity, commutativity and distributivity extend to countable sums. More general than Cormen et al. because idempotence not assumed; "idempotence is not necessary for the proof of correctness of the generic all-pairs shortest-distance algorithms of Floyd-Warshall and Gauss-Jordan [25]". *(p.6)*
- Running time of those all-pairs algorithms: O(|Q|^3 (T_plus + T_times + T_star)) where T_star is the cost of closure; space O(|Q|^2); impractical for graphs of hundreds of millions of vertices. *(p.6)*
- Section 2: weighted digraph G=(Q,E,w) over K; path weight w[pi] = (x)-product of edge weights; shortest distance delta(s,q) = (+)-sum over P(q) of w[pi], delta(s,s) = 1 (eq. 1), "when all these summations are well-defined and in K". *(p.7)*
- **Definition 8 k-closed for G:** commutative K is k-closed for G if for every cycle pi in G, (+)_{n=0}^{k+1} w[pi]^n = (+)_{n=0}^{k} w[pi]^n. Then sums over all paths equal sums over P_k(q), paths with at most k occurrences of a cycle (a finite set). Example: (R u inf, min, +) is not bounded but is 0-closed for G when G has no negative cycle. *(p.8)*
- Framework includes non-idempotent semirings, e.g. n x n real matrices with cycles weighted by powers of a nilpotent N (n-closed for G since N^(n+1) = 0). *(p.8)*
- "a straightforward extension of the classical algorithms based on a relaxation technique would not produce the correct result for non-idempotent semirings" (Figure 1, p.9). *(p.8)*
- Figure 1: edge 0 -a-> 1 and self-loop b on 1. Naive relaxation gives a, a(1+b), a(1+b)^2, ..., a(1+b)^N, "which in general could be different from the expected and correct result a (x) b*, even if b^N = b* for the semiring considered." (Re-adding the full tentative value double counts paths.) *(p.9)*
- **Generic-Single-Source-Shortest-Distance(G, s)** *(p.9)*:
  1-2. for each vertex i: d[i] <- r[i] <- 0
  3. d[s] <- r[s] <- 1
  4. S <- {s} (queue, any discipline)
  5. while S not empty:
  6-7. q <- head(S); Dequeue(S)
  8. r' <- r[q]
  9. r[q] <- 0
  10. for each edge e leaving q:
  11. if d[n[e]] != d[n[e]] (+) (r' (x) w[e]) then
  12. d[n[e]] <- d[n[e]] (+) (r' (x) w[e])
  13. r[n[e]] <- r[n[e]] (+) (r' (x) w[e])
  14-15. if n[e] not in S then Enqueue(S, n[e])
  16. d[s] <- 1
- d[q] is the estimate; r[q] is "the total weight added to d[q] since the last time q was extracted from S" (the residual). Only the residual is propagated, which deals "properly with multiplicities in the case of non-idempotent semirings". *(p.9-10)*
- Correctness via path sets D(q), R(q) with d[q] = sum over D(q), r[q] = sum over R(q); R(q) emptied at extraction, augmented by R'e when d[q] updated. *(p.10)*
