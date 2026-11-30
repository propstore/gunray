---
title: "The network of global corporate control"
authors: "Stefania Vitali, James B. Glattfelder, Stefano Battiston"
year: 2011
venue: "arXiv:1107.5728 (published PLoS ONE 6(10): e25995, doi 10.1371/journal.pone.0025995); this copy includes the Supporting Information"
---

# The network of global corporate control

**Ingestion scope (partial read, 30-minute research limit):** pages read so far: 1, 2, 3, 16, 17, 18, 19, 21, 22, 23, 35 (printed "N/36" footer = page number used here). Not read: the rest.

## Notes

### Main text
- Abstract: first investigation of the architecture of the international ownership network and of the control held by each global player; TNCs form a giant bow-tie; control flows to a small core of financial institutions. *(p.1)*
- W is the ownership matrix, W_ij in [0,1] the percentage of ownership shareholder i holds in firm j; directed weighted graph. If j owns W_jl of l, i has an *indirect ownership* of l; "In the simplest case, this amounts trivially to the product of the shares of direct ownership W_ij W_jl." Value v of firms (e.g. operating revenue): W_ij v_j to i in the direct case, W_ij W_jl v_l in the indirect case; "This computation can be extended to a generic graph, with some important caveats [17, SI Secs. 3.1 and 3.2]." *(p.2-3)*
- Fig. 1 B caption: "With cycles one has to take into account the recursive paths, see SI Appendix, Sec. 3.1." *(p.2)*
- Network control: c_i^net = sum_j C_ij v_j + sum_j C_ij c_j^net; "the total amount of economic value over which i has an influence". *(p.3)*
- "especially in graphs with many cycles ..., the computation of c^net, in the basic formulation detailed above, severely overestimates the control assigned to actors in two cases: firms that are part of cycles (or cross-shareholding structures), and shareholders that are upstream of these structures." A partial solution for small networks was in [18]; earlier large-network work neglected this issue [11]. *(p.3)*

### SI Sec. 3.1 (network control, network value)
- Eq. (1): c^net = C c^net + C v, C in {L, T, R} one of three direct control matrices (linear, threshold, relative). Eq. (2): c^net = (I - C)^-1 C v =: C~ v. *(p.17)*
- **Condition stated (verbatim):** "For the matrix (I - C) to be non-negative and non-singular, a sufficient condition is that the Frobenius root of C is smaller than one, lambda(C) < 1. This is ensured by the following requirement: in each strongly connected component S there exists at least one node j such that sum_{i in S} C_ij < 1. This means that there exists no subset of k firms (k = 1, ..., n) that are entirely controlled by the k firms themselves, a condition which is always fulfilled." (Note by reader: the text says "(I - C)" non-negative; from context the claim concerns (I - C)^-1; recorded verbatim, not corrected.) *(p.17)*
- "By taking the series expansion of (I - C)^-1, it can be proven that: C(I - C)^-1 = (I - C)^-1 C." C~ coincides with the solution of Eq. (3): C~_ij = C_ij + sum_k C~_ik C_kj. "This is corresponds to the definition of integrated ownership given in [6]." c^net = "the value of control an economic actor gains from all its direct and indirect paths in the network." *(p.17)*
- Flow interpretation: phi_i(t+1) = sum_j A_ij phi_j(t) + sum_j A_ij v_j (Eq. 4); steady state phi = A phi + A v (Eq. 5), formally identical to Eq. (1). Network control = inflow of control over value. *(p.17)*
- Network value v^net = C v^net + v (Eq. 6), akin to Hubbell index; solution v^net = (I - C)^-1 v; C v^net = C(I-C)^-1 v = C~ v (Eq. 7); v^net = C~ v + v = c^net + v (Eq. 8). *(p.18)*
- c^net = C~ v = C v^net: control from intrinsic value reachable by all direct and indirect paths, or control given by the network value of directly controlled firms. *(p.18)*

### SI Sec. 3.2 (algorithm remedying the problems)
- Three drawbacks: (1) "the computation overestimates control when there are cycles in the network (for example in an SCC), i.e., when the number of inter-firm cross-shareholdings grows [10]"; (2) paradox: a root-node r reaching an SCC with an arbitrarily small share is assigned the sum of the intrinsic value of all nodes in the SCC; in a dense SCC "control flows through the nodes many times"; "since control corresponds to the total inflow over an infinite time this exaggerates the control of the nodes in the SCC and all the control ultimately flows to the root-nodes"; (3) inverse intractable for large networks. *(p.18)*
- Per-node correction: for node i, BFS the subnetwork downstream of i including i; take links from C "except for the links pointing to i which are removed. This ensures that there are no cycles involving i present in the subnetwork." Relabel i = 1; B = [[0, d],[0, B^sub]] (Eq. 9), d row vector of links from node 1. *(p.19)*
- Eq. (10): v^net(1) = [B(I - B)^-1 v]_1 + v_1 = d(I^sub - B^sub)^-1 v^sub + v_1 =: d~ . v^sub + v_1; c^net(1) := d~ . v^sub = d(I^sub - B^sub)^-1 v^sub. *(p.19)*
- "if node i has zero in-degree, this procedure yields the same result as the previous formula". "In the next section it is shown that our calculation is in fact equivalent to the correction proposed by [10] to address the problems of the overestimation of network value in the case of ownership due to the presence of cycles." *(p.19)*
- SI Sec. 3 intro: first problem "the control assigned to firms that are part of cross-shareholding structures is overestimated"; second, "a similar overestimation of the control of the shareholders who are themselves not owned by others"; "These two problems require independent solutions." *(p.16)*
- SI 3.1: three direct-control models; LM: L_ij = W_ij (one-share-one-vote); TM: full control to holder above threshold (50%), others zero; RM: R_ij := W_ij^2 / (sum_l W_lj^2). Network portfolio value p_i^net = sum_j W_ij v_j + sum_j W_ij p_j^net. *(p.16-17)*

### SI Sec. 3.3 (equivalence with the correction of [10])
- Eq. (11): v^net = C~ v + v, "In [6] the notion of network value was introduced based on ownership", "which in [10] was identified as being problematic". [10] introduced Eq. (12): C^_ij := C_ij + sum_{k != i} C^_ik C_kj. "This means that the original matrix C defined in Eq. (3) is corrected by removing all indirect self-loops of any node i. If the network has no cycles, then Eqs. (3) and (12) yield identical solutions." *(p.21)*
- Eq. (13): D := diag((I - C)^-1)^-1 = I - diag(C^). Eq. (14): C^ = D C~. Eq. (15): v^^net = D v^net = C^ v + D v. *(p.21)*
- Eqs. (16)-(19): B~(i)_ij = C^_ij - C^_ii; B~(i)_i* + I_i* = C^_i* + D_i*; C^_i* v + D_i* v = D_i*(C~_i* v + v_i) = D_i* v^net = v^^net_i = B~_i*(i) v + v_i = c^net(i) + v_i = v^net(i). "This concludes that our BFS method and the results in [10] are identical." *(p.22)*
- SI 3.4 example: Fig. S4 bow-tie 1 -> SCC{2,3,4,5} -> 6, v = (1,...,1), C = W; uncorrected v^net = (6, 50, 27, 49, 55, 1)^t (Eq. 20), illustrating the overestimate (node 1 with a 0.1 share gets network value 6 = all value). *(p.22)*
- "although the total value present in the network is 6 = sum_i v_i, firm 5 has an disproportionately large network control of v_5^net = 54, highlighting the problem of overestimating the control in the presence of cycles." *(p.23)*
- Correction operator D = diag(1.000, 0.100, 0.162, 0.095, 0.086, 1.000) (Eq. 21); corrected v^^net = (6.000, 5.000, 4.378, 4.667, 4.714, 1.000) (Eq. 22): "reduces the values of the firms in the core ... by approximately one order of magnitude. This confirms that v^^net and c^^net are indeed the right measures to consider in the presence of SCCs". *(p.23)*
- Second problem remains: root nodes accumulate all control; Eq. (10) gives v^net(.) = (1.500, 5.000, 4.378, 4.667, 4.714, 1.000) (Eq. 23); "v_1^net = v^^_1^net = 6 >= v^net(1) = 1.5". Summary: v^net overestimates control in the SCC by construction; v^^net always assigns root nodes the highest control; only v^net(.) puts root, SCC and leaf nodes on par. *(p.23)*
- Reader note: no statement read on pages 1-3, 16-19, 21-23 that the integrated stakes of all owners of one company sum to a fixed total (question asked of this source); the paper reads the per-company value sums against total value 6 only as a sanity illustration (p.23).
- Both methods still suffer root nodes accumulating all control; algorithm partitions the bow-tie into IN (+T&T), SCC, OUT and computes OUT, then OUT->SCC, ... *(p.19)*
- Reference list (p.35): [6] = Brioschi, Buzzacchi, Colombo 1989, J. Bank. Financ. 13:747-772 (source of integrated ownership, Eq. 3); [10] = Baldone, Brioschi, Paleari 1998, 4th JAFEE conference (source of the self-loop correction, Eq. 12).
