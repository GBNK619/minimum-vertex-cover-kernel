import os
import sys

sys.setrecursionlimit(10000)


def mis_size(adj, n):
    """Exact maximum independent set size for an n-vertex graph.

    adj[v] is a bitmask of the neighbours of v (no self bit).
    The search works on candidate masks P: leaf/isolated vertices are
    taken greedily (always safe), disconnected masks split into their
    connected components, and otherwise it branches on a maximum-degree
    vertex, include versus exclude, with memoisation of small kernels.
    """
    if n == 0:
        return 0
    closed = [adj[v] | (1 << v) for v in range(n)]
    memo = {}

    def components(p):
        comps = []
        rest = p
        while rest:
            seed = rest & -rest
            comp = seed
            frontier = seed
            while frontier:
                # Expand frontier by one neighbourhood step inside p.
                reached = 0
                f = frontier
                while f:
                    lsb = f & -f
                    reached |= adj[lsb.bit_length() - 1]
                    f ^= lsb
                frontier = reached & p & ~comp
                comp |= frontier
            comps.append(comp)
            rest ^= comp
        return comps

    def solve(p):
        if p == 0:
            return 0
        pc = p.bit_count()
        if pc == 1:
            return 1
        if pc <= 22:
            hit = memo.get(p)
            if hit is not None:
                return hit

        # Leaf / isolated reduction: a vertex of degree 0 or 1 inside P
        # belongs to some maximum independent set, so take it, delete it
        # together with its neighbours, and repeat.
        taken = 0
        while p:
            leaf = -1
            q = p
            while q:
                lsb = q & -q
                v = lsb.bit_length() - 1
                if (adj[v] & p).bit_count() <= 1:
                    leaf = v
                    break
                q ^= lsb
            if leaf < 0:
                break
            taken += 1
            p &= ~closed[leaf]

        if p == 0:
            result = taken
        else:
            comps = components(p)
            if len(comps) > 1:
                result = taken
                for comp in comps:
                    result += solve(comp)
            else:
                # Branch on a maximum-degree vertex of the component.
                branch_v = -1
                branch_deg = -1
                q = p
                while q:
                    lsb = q & -q
                    v = lsb.bit_length() - 1
                    deg = (adj[v] & p).bit_count()
                    if deg > branch_deg:
                        branch_deg = deg
                        branch_v = v
                        if deg == p.bit_count() - 1:
                            break
                    q ^= lsb
                # Include branch first: it usually gives a strong value
                # that lets the simple popcount bound prune the exclude
                # branch when that branch cannot possibly beat it.
                include = 1 + solve(p & ~closed[branch_v])
                rest_pc = p.bit_count() - 1
                if rest_pc <= include:
                    result = taken + include
                else:
                    exclude = solve(p & ~(1 << branch_v))
                    result = taken + (include if include >= exclude else exclude)

        # Memoise only when p is still the original mask (no leaf taken).
        if pc <= 22 and taken == 0:
            memo[p] = result
        return result

    return solve((1 << n) - 1)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))
    pos = 0
    answers = []
    if nums:
        total = nums[pos]
        pos += 1
        end = len(nums)
        for _ in range(total):
            if pos + 1 >= end:
                break
            n = nums[pos]
            m = nums[pos + 1]
            pos += 2
            adj = [0] * n
            for _ in range(m):
                if pos + 1 >= end:
                    break
                u = nums[pos]
                v = nums[pos + 1]
                pos += 2
                if 0 <= u < n and 0 <= v < n and u != v:
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
            answers.append(n - mis_size(adj, n))

    os.makedirs(out_dir, exist_ok=True)
    if name.endswith(".in"):
        out_name = name[:-3] + ".out"
    else:
        out_name = name + ".out"
    text = ("\n".join(str(a) for a in answers) + "\n") if answers else ""
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(text.encode("ascii"))


if __name__ == "__main__":
    main()
