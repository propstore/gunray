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
