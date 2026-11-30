---
title: "Two characterizations of inverse-positive matrices: the Hawkins-Simon condition and the Le Chatelier-Braun principle"
authors: "Takao Fujimoto, Ravindra R. Ranade"
year: 2004
venue: "Electronic Journal of Linear Algebra 11, pp. 59-65"
doi_url: "https://doi.org/10.13001/1081-3810.1122"
---

# Two characterizations of inverse-positive matrices

**Ingestion scope:** pages read so far: 59, 60, 61, 62, 63, 64; p.65 (references) not read (7 pages total, 59-65; retrieved from the Crossref-listed publisher link journals.uwyo.edu/index.php/ela/article/download/245/245). Page numbers are printed journal page numbers.

## Notes

- Abstract: "(a weak version of) the Hawkins-Simon condition is satisfied by any real square matrix which is inverse-positive after a suitable permutation of columns or rows." *(p.59)*
- Intro: "The Hawkins-Simon condition [9], so called in economics, requires that every principal minor be positive, and they showed the condition to be necessary and sufficient for a Z-matrix (a matrix with nonpositive off-diagonal elements) to be inverse-positive." Ostrowski [12] used it to define an M-matrix ("an inverse-positive Z-matrix"); Berman and Plemmons [1, Ch.6] list many equivalent conditions. "Georgescu-Roegen [8] argued that for a Z-matrix it is sufficient to have only leading (upper left corner) principal minors positive, which was also proved in Fiedler and Ptak [5]." Nikaido [10], [11] prove by induction; Dasgupta [3] by indirect input. *(p.59)*
- Definition used in the paper: WHS (weak Hawkins-Simon) condition = all leading principal minors positive. *(p.59)*
- Notation: x > y iff x - y in R^n_+ - {0}; x >> y iff x - y in int(R^n_+); applied to matrices similarly. *(p.60)*
- Property 1: "A is inverse-positive" is equivalent to: for any b in int(R^n_+), Ax = b has a solution x in int(R^n_+). *(p.60)*
- Theorem 3.1: "Let A be inverse-positive. Then the WHS condition is satisfied when a suitable permutation of columns (or rows) is made." Proof by Gaussian elimination: at each step a variable with positive coefficient exists by Property 1; after column permutation the pivot at step k equals (leading k x k minor)/(leading (k-1) x (k-1) minor), and the RHS of the k-th equation is the corresponding bordered minor over the same denominator. Rows: transpose and apply the same proof. *(p.60-61)*
- **Corollary 3.2: "When A is a Z-matrix, the WHS condition is necessary and sufficient for A to be inverse-positive."** Necessity: for Z-matrix A, "as elimination proceeds, a positive entry is always given at the upper left corner with the other entries (or coefficients) on the top equation being all non-positive, while the RHS of each equation always remains positive. This implies that the WHS condition holds (without any permutation)." Sufficiency: with b >> 0, elimination ends at a single-variable equation with both coefficients positive, so x_n > 0, and back-substitution gives x >> 0; b arbitrary, so A is inverse-positive. "This corollary is well known": Nikaido [10, p.90, Theorem 6.1], Nikaido [11, p.14, Theorem 3.1], Berman and Plemmons [1, p.134]. "(In the diagram of Berman and Plemmons [1, p.134], the N conditions (inverse-positivity) are not connected with the E conditions (WHS) for general matrices.)" *(p.62)*
- Theorem 3.3 (Le Chatelier-Braun): if A^-1 has last column and bottom row non-negative and |A_(n,n)| > 0, each element of the inverse of A_(n,n) is <= the corresponding element of A^-1. Proof via Cramer's rule on system (3.1). *(p.62)*
- Corollary 3.4: A inverse-positive and WHS satisfied implies each element of inverse of A_(n,n) <= corresponding element of A^-1. *(p.63)*
- Sec. 4 examples: A = [[-2,1],[7,-3]], A^-1 = [[3,1],[7,2]]: inverse-positive but not WHS as given; exchanging columns gives the M-matrix [[1,-2],[-3,7]] (inverse [[7,2],[3,1]]), which "satisfies the normal Hawkins-Simon condition". So for a general (non-Z) matrix the order of columns matters. Second example A = [[1,-9,8],[0,12,-12],[-1,6,-4]], A^-1 = [[2,1,1],[1,1/3,1],[1,1/4,1]]: "not an M-matrix", no permutation P makes PA or AP satisfy the normal (all principal minors) condition, but WHS holds. Third example A = [[1,-1,1],[1,1,-1],[-1,1,1]], inverse non-negative, not an M-matrix. *(p.63-64)*
- Remark 4.1: when A is an M-matrix, Ax = b can be solved as an optimization (min e.x s.t. Ax >= b, x >= 0); economic reading as labor-input minimization; Le Chatelier-Braun reading. Remark 4.2: sensitivity analysis for M-matrices, Fujimoto, Herrero, Villar [7]. *(p.64)*
- Reader note: the pivot formula on p.61 (pivot_k = D_k / D_{k-1}, D_k the k-th leading principal minor) is what links "every pivot positive in elimination without exchanges" to "all leading principal minors positive". For I - A with A >= 0, I - A is a Z-matrix (off-diagonal entries -a_ij <= 0), so Corollary 3.2 applies to it; this application is the reader's, the paper states the corollary for Z-matrices in general.
