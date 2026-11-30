---
tags: [semiring, shortest-distance, algebraic-path, transitive-closure]
---
Defines k-closed and closed semirings and gives a generic single-source shortest-distance algorithm that propagates residual weights, so it stays correct for non-idempotent semirings, together with pointers to Lehmann's Gauss-Jordan/Floyd-Warshall all-pairs algorithms (cubic cost). It shows that naive relaxation over-counts in non-idempotent semirings and that termination needs k-closedness for the cycle weights of the given graph. It is Gunray's source for residual (value-delta) semi-naive evaluation and for the algebraic-path route to exact sums over cycles.
