"""Exact finite-period search for a binary periodic word avoiding specified step sizes."""
from itertools import combinations


def search(p, target, cutoff, window, *, stop_at_witness=True):
    all_bits = (1 << p) - 1
    left = (1 << window) - 1
    right = all_bits ^ left
    minimum = (target * window + p - 1) // p
    # Each pair in a forbidden triple excludes its third vertex.
    pair = [[0 for b in range(p)] for a in range(p)]
    singleton = [0] * p
    forbidden_site = 0
    for d in range(1, cutoff + 1):
        for start in range(p):
            edge = set((start, (start+d) % p, (start+2*d) % p))
            if len(edge) == 1:
                forbidden_site |= 1 << start
            elif len(edge) == 2:
                a, b = sorted(edge)
                singleton[a] |= 1 << b
                singleton[b] |= 1 << a
            else:
                for a, b in combinations(edge, 2):
                    c, = edge - {a,b}
                    pair[a][b] |= 1 << c
                    pair[b][a] |= 1 << c
    stats = dict(left_nodes=0, left_leaves=0, right_nodes=0, found=0)
    witness = []

    def add(picked, i):
        ban = singleton[i]
        while picked:
            b = picked & -picked
            picked ^= b
            ban |= pair[i][b.bit_length()-1]
        return ban

    def extend(candidates, picked, need):
        stats['right_nodes'] += 1
        if need == 0:
            stats['found'] += 1
            if not witness:
                witness.extend(i for i in range(p) if picked >> i & 1)
            return stop_at_witness
        while candidates.bit_count() >= need:
            b = candidates & -candidates
            candidates ^= b
            i = b.bit_length() - 1
            if extend(candidates & ~add(picked, i), picked | b, need-1):
                return True
        return False

    def split(candidates, allowed_right, picked, chosen):
        stats['left_nodes'] += 1
        if chosen >= minimum:
            stats['left_leaves'] += 1
            if extend(allowed_right, picked, target-chosen):
                return True
        while candidates and chosen < target and chosen + candidates.bit_count() >= minimum:
            b = candidates & -candidates
            candidates ^= b
            i = b.bit_length()-1
            ban = add(picked, i)
            if split(candidates & ~ban, allowed_right & ~ban, picked | b, chosen+1):
                return True
        return False
    split(left & ~forbidden_site, right & ~forbidden_site, 0, 0)
    return dict(period=p, target=target, cutoff=cutoff, window=window,
                required_in_window=minimum, witness=witness, **stats)
