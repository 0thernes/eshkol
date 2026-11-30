# Progression-free periodic sets through period 127

Among bi-infinite binary words having a period from 1 through 127 and avoiding occupied positions `a, a+d, a+2d` for every integer step `1 ≤ d ≤ 27`, the largest density of ones is **2/7**. Eight residues attain it modulo 28: **0, 1, 3, 4, 9, 10, 12, 13**. An exhaustive C++ search supplies the finite upper bound. Lean checks the attaining construction at every integer start. The separate [Eshkol example](../mathematics_erdos_142_period_59.md) computes the exact maximum of 16 at period 59.

## Why the search covers each period

For a period `p`, a strict improvement would have at least `t = floor(2p/7)+1` ones. Removing ones preserves admissibility, so a search at exactly `t` suffices. Every occupied residue belongs to exactly `w = min(p,28)` cyclic windows of length `w`. Averaging gives a window with at least `ceil(wt/p)` occupied positions. Rotate that window to start at zero. The search enumerates its admissible subsets meeting the quota and extends each into the remaining positions.

Modular triples can repeat residues even though the original integer sites are distinct. The solver treats a one-residue triple as a forbidden site and a two-residue triple as a forbidden pair. For example, step `p` forbids every site when `p ≤ 27`. To bound the remaining capacity, the C++ implementation divides candidate sites into blocks of 12. For each block it uses the maximum admissible cardinality among all submasks. Every progression within such a block has a forbidden step. Ignoring progressions between blocks gives a safe upper bound.

Each row of [periods.csv](periods.csv) records the threshold, window quota, number of prefixes, suffix search nodes, verdict and witness. All 127 improving thresholds have verdict zero. The bit mask supports periods through 127. At period 128 the first improving size would be 37, and the known unrestricted upper bound `384/1321` still permits `37/128`. The result concerns bounded steps and periods. Erdős problem 142 asks instead for an asymptotic equivalent for the largest progression-free subset of an ordinary interval as its length tends to infinity. [Atlas cutoff-27 bound](https://github.com/0thernes/erdos-142-atlas/blob/c7ae6b7d559807280ff162b129d5b2ea4b0796d8/lab/astra_multilag/README.md) · [Problem 142](https://www.erdosproblems.com/142)

## Reproduce

Run the commands in this directory with Python 3.10 or later. The quick check validates the saved rows, the period-28 witness, and a deliberately invalid enlargement.

```sh
python3 -B verify.py
```

For a full replay use a C++20 compiler with unsigned 128-bit integer support, such as GCC or Clang on a supported 64-bit target. On Linux or macOS:

```sh
c++ -O3 -std=c++20 bounded_period.cpp -o bounded_period
python3 -B verify.py --solver ./bounded_period --jobs 4
```

On Windows, using MinGW-w64 GCC and the Python launcher:

```powershell
g++ -O3 -std=c++20 bounded_period.cpp -o bounded_period.exe
py -3 -B verify.py --solver .\bounded_period.exe --jobs 4
```

The recorded full replay used Windows x64 and MinGW-w64 GCC. The verifier requests witnesses at four attainable thresholds, checks them directly, then recomputes every recorded decision and node count. Set `--jobs` to the number of searches to run at once. For a single decision, use `./bounded_period 59 59 17` (or `.\bounded_period.exe 59 59 17` in PowerShell).

The slower `python3 -B verify.py --independent` uses a separate Python search, checks 205 small instances against powerset enumeration, reproduces the period-59 counts, and excludes improvements at the 18 periods through 100 where the prior `384/1321` upper bound permits one. On Windows use `py -3 -B verify.py --independent`. The full 127-period upper bound depends on the C++ implementation.

With Lean and its standard library, run `lean Cutoff27Witness.lean`. The file proves period-28 invariance, exactly eight occupied residues per period, and absence of the forbidden triple at every integer start. It has been checked with Lean 4.12.0 and 4.35.0. Its proof covers the lower-bound witness.
