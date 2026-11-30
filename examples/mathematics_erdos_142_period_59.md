# A period-59 progression search in Eshkol

Among 59-periodic subsets of the integers with no three occupied positions of the form `a, a+d, a+2d` for `1 ≤ d ≤ 27`, the largest number of occupied residues is **16**. The 16 residues below give an example. The start and all three terms are read modulo 59.

```text
0 1 3 4 9 10 12 13 29 30 32 33 39 40 42 43
```

## Run the example

Run this command from the root of the Eshkol checkout with `eshkol-run` on the executable path.

```sh
eshkol-run --no-stdlib -r examples/mathematics_erdos_142_period_59.esk
```

A successful run prints the following output.

```text
target window-quota prefixes completions
(16 8 106960 78)
(17 9 24151 0)
PASS
```

The program prints `FAIL` and exits with status 1 if either count differs. The 78 completions count labeled configurations with a qualifying **fixed** window at positions 0 through 27. Rotating a set can change whether that window qualifies.

## Why zero completions excludes every 17-point configuration

For a set of size `t`, its 59 cyclic windows of length 28 contain each occupied residue exactly 28 times. At least one window therefore has at least `ceil(28*t/59)` occupied residues. Translate the set to put such a window at position zero. Translation preserves all the forbidden progressions, including those that cross the period boundary.

The program branches on including or skipping each position in increasing order. Including a site updates the count of occupied pairs that would make each remaining site illegal. The table covers the new site's three possible roles in a progression and every allowed step. The search discards branches that cannot reach the target or fill the window quota. Zero completions at 17 rules out every larger set by taking a 17-point subset. The attainable target 16 provides a positive control.

Erdős problem 142 asks for an asymptotic formula for progression-free subsets of ordinary integer intervals. This program checks one period and one bounded range of steps. [Problem statement](https://www.erdosproblems.com/142)

The [full census through period 127](erdos_142_periods/README.md) includes the exhaustive search, a Python reference, and a Lean proof of the density-2/7 construction.
