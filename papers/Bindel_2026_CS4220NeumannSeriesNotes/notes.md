---
title: "CS 4220 Numerical Analysis, lecture notes for 2026-01-30 (Cornell University)"
authors: "David Bindel"
year: 2026
venue: "University lecture notes, https://www.cs.cornell.edu/courses/cs4220/2026sp/lec/2026-01-30.pdf"
note: "Open university lecture notes, used because no textbook source could be retrieved in the research window."
---

# CS 4220 lecture notes, 2026-01-30

**Ingestion scope:** pages read: 1, 2 (printed page numbers). Pages 3-8 (matrix calculus, sensitivity, conditioning) intentionally not read: outside the questions asked (30-minute limit).

## Notes

- Title: "CS 4220: Numerical Analysis. Neumann series, sensitivity, conditioning", David Bindel, 2026-01-30. *(p.1)*
- Induced norm ||A|| = sup ||Av||/||v||; submultiplicative ||Av|| <= ||A|| ||v||, ||AB|| <= ||A|| ||B||; ||A||_1 = max_j sum_i |a_ij| (max column sum), ||A||_inf = max_i sum_j |a_ij| (max row sum); "These norms are nice because they are easy to compute". *(p.1)*
- **Neumann series (stated and proved):** "Suppose F is a square matrix such that ||F|| < 1 in some operator norm". ||F^j|| <= ||F||^j; partial sums satisfy (I - F) sum_{j=0}^n F^j = I - F^{n+1}; so ||(I - F) sum_{j=0}^n F^j - I|| <= ||F||^{n+1} -> 0, "i.e. I - F is invertible and the inverse is given by the convergent power series (the geometric series or Neumann series) (I - F)^-1 = sum_{j=0}^inf F^j." Bound ||(I - F)^-1|| <= sum ||F||^j = 1/(1 - ||F||). *(p.2)*
- Consequence: if ||A^-1 E|| < 1 then ||(A + E)^-1|| <= ||A^-1|| / (1 - ||A^-1 E||). *(p.2)*
- Reader note: this source proves only the sufficient direction (some operator norm < 1). It does not state the spectral-radius necessary-and-sufficient condition, and says nothing about non-negative matrices or M-matrices.
