# Strategy

## Reduction to maximum independent set

For any graph, the complement of a minimum vertex cover is a maximum
independent set, and vice versa. So each answer is the number of vertices
minus the size of a maximum independent set (MIS). The solver therefore
concentrates entirely on computing the MIS size exactly; the vertex-cover
size follows by subtraction.

## Bitmask representation

With at most 40 vertices per graph, every vertex set fits in a single
Python integer used as a bitmask. Each vertex stores its neighbourhood as
one such mask, which makes duplicate or reversed edges harmless: setting
the same bit twice changes nothing. The search state is a candidate mask
P, the set of vertices still available to join the independent set.
Deleting a vertex, or a vertex together with all of its neighbours, is a
single mask operation, and population counts give set sizes directly.
Input is parsed by splitting the whole file into integers once and walking
them with an index pointer, so parsing stays linear and cheap even for the
full batch of 64 graphs.

## Leaf reduction

A vertex of degree 0 or 1 inside the candidate set can always be placed in
some maximum independent set: an isolated vertex conflicts with nobody, and
for a leaf, swapping its sole neighbour out in favour of the leaf never
shrinks a solution. The solver therefore takes such vertices immediately,
removes them together with their neighbours, adds one per taken vertex to
the running total, and repeats until every remaining vertex has degree at
least two. This collapses trees and sparse fringes without any branching.

## Component splitting

If the candidate set falls apart into several connected components, the
components share no edges, so their optima simply add up. The solver
detects components by repeatedly expanding a seed vertex through its
neighbours inside the candidate set. Splitting keeps each subproblem
small, which matters because the search cost grows exponentially in the
size of a single connected kernel, not in the total vertex count. A
one-vertex component contributes exactly one.

## Branch and bound

What remains after reductions is a connected kernel whose minimum degree
is at least two. The solver branches on a maximum-degree vertex v, which
maximises the damage done by the include branch:

- Include v: gain one, and delete v plus all of its neighbours.
- Exclude v: delete only v.

The better of the two values is the exact optimum for the kernel. The
include branch is evaluated first; its value, combined with the trivial
upper bound that the exclude branch can contain at most every remaining
vertex, sometimes proves the exclude branch cannot win, in which case it
is pruned without exploration. Pruning only ever discards branches that
provably cannot beat a value already achieved, so the result stays exact.

Dense graphs finish quickly because including a high-degree vertex deletes
most of the kernel at once; in a complete graph it deletes everything.
Sparse graphs benefit most from leaf reduction and component splitting,
which shrink the kernel before branching starts.

## Memoised small kernels

Different branch choices often lead to the same small candidate mask. For
kernels of at most 22 vertices the solver memoises exact results by mask,
turning repeated subproblems into dictionary lookups. Larger kernels are
not stored, keeping memory bounded while still capturing the repeated
structure where it is densest.

## Correctness summary

Every step is either a safe reduction (leaf taking, component splitting),
an exhaustive case split (include versus exclude), a provably safe prune,
or a cached exact value. Nothing is approximated or randomised, so the
reported sizes are the true minima for every graph in the batch.
# validation
