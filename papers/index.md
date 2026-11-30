# Papers

## [Computing Generalized Specificity](Stolzenburg_2003_ComputingGeneralizedSpecificity/notes.md)  (argumentation, defeasible-reasoning, specificity)
This paper gives computational characterizations of generalized specificity for DeLP arguments using activation sets and derivation-tree path sets. It shows that fixed rule priorities are not evidence-sensitive enough when strict background knowledge and multi-antecedent defeasible rules are present. It is directly relevant to Gunray's generalized-specificity preference implementation and property tests.

## [The making of SPINdle](Lam_2009_MakingSPINdle/notes.md)  (defeasible-reasoning, spindle, implementation)
This implementation paper describes SPINdle's proof-tag target, preprocessing architecture, normalisation of superiority/defeaters, and conclusion-generation process. It is directly relevant to Gunray's SPINdle fixture projection work.

## [A Semantic Decomposition of Defeasible Logics](Maher_1999_SemanticDecomposition/notes.md)  (defeasible-reasoning, metaprogramming, well-founded-semantics)
This paper decomposes defeasible logic into executable metaprogram predicates such as `definitely`, `not_definitely`, `defeasibly`, and `not_defeasibly`. It is the clearest source for treating negative proof tags as explicit classifications rather than absence of answers.

## [Argumentation Semantics for Defeasible Logic](Governatori_2004_ArgumentationSemantics/notes.md)  (argumentation, ambiguity, defeasible-reasoning)
This paper gives argumentation semantics for ambiguity propagation and ambiguity blocking, with an appendix metaprogram showing that the key implementation distinction is whether opposition is evaluated through `supported` or `defeasibly`.

## [Convergence of Datalog over (Pre-) Semirings](Khamis_2021_ConvergenceDatalogOverPre/notes.md)  (semiring, datalog, fixpoint, convergence, provenance)
Defines datalog over partially ordered pre-semirings and characterizes exactly when naive evaluation terminates (iff the core semiring is stable), with an O(N^3) Gaussian-elimination route for linear programs and semi-naive evaluation for complete distributive dioids. Convergence source for annotated (semiring) Datalog. Partial read; see notes.

## [Semiring Frameworks and Algorithms for Shortest-Distance Problems](Mohri_2002_SemiringFrameworksShortestDistance/notes.md)  (semiring, shortest-distance, algebraic-path, transitive-closure)
k-closed and closed semirings, a residual-propagation shortest-distance algorithm correct for non-idempotent semirings, and pointers to Lehmann Gauss-Jordan all-pairs algorithms. Source for value-delta semi-naive evaluation. Partial read; see notes.

## [The network of global corporate control](Vitali_2011_NetworkGlobalCorporateControl_arXiv/notes.md)  (ownership-network, integrated-ownership, cross-shareholding)
arXiv version with Supporting Information. It defines network control c = (I - C)^-1 C v (integrated ownership, all walks) and the self-loop correction D = diag((I - C)^-1)^-1 from Baldone et al., with a worked bow-tie example. It is the source for what the all-walks sum means on ownership loops. Partial read; see notes.

## [Two characterizations of inverse-positive matrices: the Hawkins-Simon condition and the Le Chatelier-Braun principle](Fujimoto_2004_HawkinsSimonInversePositive/notes.md)  (hawkins-simon, m-matrix, gaussian-elimination)
It proves by Gaussian elimination that, for a Z-matrix, all leading principal minors positive (equivalently, all elimination pivots positive without exchanges) is necessary and sufficient for inverse-positivity. It is the source for Gunray's exact rational pivot test on I - A.

## [Spectral Methods in Complex Systems](Caravelli_2025_SpectralMethodsComplexSystems/notes.md)  (neumann-series, hawkins-simon, m-matrix)
A 480-page book. Only the pages on the Neumann series, the Hawkins-Simon theorem (A >= 0: (I - A)^-1 >= 0 iff all principal minors of I - A positive iff rho(A) < 1, with a proof sketch) and the M-matrix characterizations were read. Partial read; see notes.

## [CS 4220 lecture notes: Neumann series, sensitivity, conditioning](Bindel_2026_CS4220NeumannSeriesNotes/notes.md)  (neumann-series, lecture-notes)
Cornell university lecture notes with a full proof that ||F|| < 1 in an operator norm implies (I - F)^-1 = sum F^j. Pages 1-2 read.

## [Backbone of complex networks of corporations: The flow of control](Glattfelder_2009_BackboneComplexNetworksCorporations/notes.md)  (ownership-network, integrated-ownership)
It defines integrated ownership or control A~ = (I - A)^-1 A, with the definitional constraint that the direct stakes in each company sum to at most 1 and the SCC sufficient condition for lambda(A) < 1. Partial read (pp.7-8); see notes.
