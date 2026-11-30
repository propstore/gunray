---
title: "Backbone of complex networks of corporations: The flow of control"
authors: "J. B. Glattfelder, S. Battiston"
year: 2009
venue: "arXiv:0902.0878 (Phys. Rev. E 80)"
---

# Backbone of complex networks of corporations: The flow of control

**Ingestion scope (partial, 30-minute research limit):** 24 PDF pages; pages read so far: 7, 8. Pages 7-10 targeted (located by searching the PDF for "integrated", "Brioschi", "Baldone"). Page numbers are PDF page numbers.

## Notes

### III.4 Level 3: adding nontopological values (p.7-8)
- v_j = market capitalization (thousand USD) as node state variable. Portfolio value p_i := sum_{j=1}^{k_i^out} W_ij v_j (Eq. 5); control value c_i := sum_j H_ij v_j (Eq. 6), H_ij the fraction of control (their Eq. 3, Appendix B). *(p.7)*
- "Eq. (6) only considers direct neighbors. To address the question of how control propagates via all possible direct and indirect ownership paths, the so-called integrated model has been proposed [32]". A_ij = ownership (W_ij) or control (H_ij) that company i has directly on company j. **"By definition, it holds that sum_{i=1}^n A_ij <= 1; j = 1, ..., n." (Eq. 7)** *(p.7)*
- "When some shareholders of company i are not identified or are outside the sample n, the inequality becomes strict." *(p.8)*
- Integrated model: A~_ij := A_ij + sum_n A_in A~_nj (Eq. 8), "where the tilde denotes integrated ownership or control"; A~ = A + A A~ (Eq. 9); A~ = (I - A)^-1 A (Eq. 10). *(p.8)*
- "For the matrix (I - A) to be non-negative and non-singular, a sufficient condition is that the Frobenius root is smaller than one, lambda(A) < 1. This is ensured by the following requirement: in each strongly connected component S there exists at least one node j such that sum_{i in S} A_ij < 1. In an economic setting, this means that there exists no subset of k firms (k = 1, ..., n) that are entirely owned by the k firms themselves. A condition which is always fulfilled in ownership networks [32]." No proof given here. *(p.8)*
- Integrated control value c~_i := sum_j H~_ij v_j (Eq. 11): "the value of control a shareholder gains from companies reached by all direct and indirect paths of ownership". *(p.8)*
- Reader note: no self-loop correction appears on p.7-8. Eq. 7 constrains direct stakes only; p.7-8 state no total for integrated stakes. Reference [32] not yet identified (reference list not read).
