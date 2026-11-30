# Abstract

## Original Text (Verbatim)

We define general algebraic frameworks for shortest-distance problems based on the structure of semirings. We give a generic algorithm for finding single-source shortest distances in a weighted directed graph when the weights satisfy the conditions of our general semiring framework. The same algorithm can be used to solve efficiently classical shortest paths problems or to find the k-shortest distances in a directed graph. It can be used to solve single-source shortest-distance problems in weighted directed acyclic graphs over any semiring. We examine several semirings and describe some specific instances of our generic algorithms to illustrate their use and compare them with existing methods and algorithms. The proof of the soundness of all algorithms is given in detail, including their pseudocode and a full analysis of their running time complexity.

---

## Our Interpretation

The sum over all paths of the product of edge weights is well defined and computable when cycle weights are k-closed for the graph. Non-idempotent semirings need residual propagation rather than plain relaxation. For Gunray it supplies the residual semi-naive scheme and the closed-semiring and Gauss-Jordan background for exact sums over cycles.
