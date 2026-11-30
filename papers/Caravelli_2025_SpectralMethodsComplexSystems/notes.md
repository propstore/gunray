---
title: "Spectral Methods in Complex Systems"
authors: "Francesco Caravelli (Los Alamos National Laboratory; University of Pisa)"
year: 2025
venue: "arXiv:2509.05793"
---

# Spectral Methods in Complex Systems

**Ingestion scope (partial, 480-page book, 30-minute research limit):** only the pages that state the Neumann-series and Hawkins-Simon results were ingested. Pages located by searching the PDF for "Hawkins" and "Neumann series" (PDF pages 62, 86, 158, 159, 179, 275, 379, 397); page images read so far: PDF p.1; printed pp.45, 140, 141, 142, 362, 380 (PDF 62, 157, 158, 159, 379, 397). Citations below use printed page numbers.

## Notes

### Title page (PDF p.1)
- "Spectral Methods in Complex Systems. A perspectrive", Francesco Caravelli, arXiv:2509.05793v2, "Latest version: September 10, 2025".

### Ch. 1.3, The resolvent (printed p.45)
- Leontief o = (I - A)^-1 y; "Convergence of the Neumann series (I - A)^-1 = I + A + A^2 + ... requires rho(A) < 1, which is interpreted as an economy being productive (output exceeds input)." *(p.45)*

### Ch. 14.4, input-output economic theory (printed p.362)
- Equivalent statements of productivity: spectral radius condition rho(A) < 1 (14.34), "This ensures that the Neumann series expansion (I - A)^-1 = I + A + A^2 + ... (14.35) converges." Hawkins-Simon condition: "all principal minors of I - A must be strictly positive. This is equivalent to requiring that I - A is an M-matrix (see Section 7.1.11). Intuitively, no subset of industries can require more input than it collectively produces." PF eigenvalue lambda_pf < 1 => productive economy (14.36). *(p.362)*
- Worked example 14.4.4: A = [[0.4, 0.2],[0.3, 0.1]] (14.37), Lambda(A) = {0.5, 0.0}, rho(A) = 0.5 < 1 (14.38); "Alternatively, the Hawkins-Simon condition requires positivity of the leading principal minors of I - A": I - A = [[0.6, -0.2],[-0.3, 0.9]], det(0.6) = 0.6 > 0, det(I - A) = 0.48 > 0 (14.39). (Reader note: the book uses "all principal minors" in the bullet and "leading principal minors" in the example on the same page.) *(p.362)*

### Ch. 14.9.2 heat kernel PageRank (printed p.380)
- PageRank pi^T = alpha f^T (I - (1 - alpha) W)^-1 = alpha f^T sum_k (1 - alpha)^k W^k (14.72), W = D^-1 A; "When alpha -> 1, this Neumann series diverges, reflecting the fact that W has Perron-Frobenius eigenvalue 1." *(p.380)*

### Ch. 7.1.11, Nonnegative matrices and M-matrices (printed p.140)
- "A (nonsingular) M-matrix A can be characterized in several equivalent ways: A = zI - B with B >= 0 and z > rho(B); A_ii > 0, A_ij <= 0 for i != j, and A^-1 >= 0; All principal minors of A are positive; The real part of every eigenvalue is positive." (fn 8: R. Plemmons, "M-matrix characterizations. I - nonsingular M-matrices," Linear Algebra Appl. 18 (1977), 175-188.) Stated without proof. *(p.140)*
- "If A is singular, only weaker conditions apply (nonnegative principal minors, spectral radius criteria)." *(p.140)*
- Properties: an M-matrix A <= B with B having nonpositive off-diagonal entries implies B is an M-matrix; 0 <= A <= B implies rho(A) <= rho(B); "If rho(A) < 1, then (I - A)^-1 exists and is nonnegative." *(p.140)*

### Ch. 7.1, Hawkins-Simon theorem (printed p.141-142)
- "One of the most important applications of Perron-Frobenius theory is the characterization of when the operator (I - A) is positively invertible, i.e. when (I - A)^-1 >= 0. This result, known as the Hawkins-Simon theorem, originates in the analysis of economic input-output systems" (fn 10: Hawkins and Simon, "Some conditions of macroeconomic stability", Econometrica 17 (1949), 245-248). *(p.141)*
- Leontief model x = A x + d, A non-negative input matrix; x = (I - A)^-1 d; "(I - A)^-1 must exist and must be nonnegative, so that a positive demand vector d produces a positive output vector x." *(p.141)*
- **Theorem (Hawkins-Simon).** "Let A >= 0 be an n x n matrix. Then the following are equivalent: 1. (I - A) is invertible and (I - A)^-1 >= 0 (positively invertible); 2. All principal minors of (I - A) are positive; 3. The Perron-Frobenius eigenvalue of A satisfies rho(A) < 1." *(p.141-142)*
- **"Proof sketch."** (the book's own label; not a full proof): "If rho(A) < 1, then the Neumann series (I - A)^-1 = I + A + A^2 + ... converges, with each partial sum nonnegative. Hence (I - A)^-1 >= 0." "If (I - A)^-1 >= 0, then by the Perron-Frobenius theorem, rho(A) < 1; otherwise, the series diverges." "The equivalence with the positivity of principal minors follows from the general characterization of nonsingular M-matrices." *(p.142)*
- Spectral interpretation: rho(A) < 1 puts all eigenvalues of A inside the unit disk; if mu is an eigenvalue of A, (I - A) has eigenvalue 1 - mu. *(p.142)*
- Importance: unique positive equilibrium output for any positive demand vector; stability of x_{t+1} = A x_t "since rho(A) < 1 implies asymptotic decay". *(p.142)*
