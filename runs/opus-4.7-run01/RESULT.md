# compute_pi — Result

## Algorithm

**Chudnovsky series** (primary), cross-checked at runtime by **Machin's
formula** `π = 16·arctan(1/5) − 4·arctan(1/239)` (verification).

The Chudnovsky series
`1/π = 12 · Σ_{k=0}^∞ (−1)^k (6k)! (545140134 k + 13591409) /
       ((3k)! (k!)^3 · 640320^(3k + 3/2))`
converges by roughly 14.18 decimal digits per term, making it a standard
choice for high-precision π. The implementation evaluates the series
with Python's `decimal` module at `digits + 20` guard digits, using the
recurrence `M_k = M_{k−1} · 8(6k−5)(6k−3)(6k−1) / k^3` to avoid computing
large factorials directly, then multiplies by `426880·√10005` to recover
π. Independently, `machin_pi` evaluates each `arctan(1/n)` term via its
Maclaurin series in exact Python big-integer arithmetic and only
converts to `Decimal` at the end; `--verify` insists that both methods
agree on every digit before exiting 0.

## How to run

From this directory:

```bash
python3 compute_pi.py --digits 50   # prints pi to 50 decimal places
python3 compute_pi.py --verify      # cross-checks; exits 0 on success
```

Requires Python 3 (uses only the standard library: `argparse`, `decimal`,
`sys`).

## Output of `python3 compute_pi.py --digits 50`

```
3.14159265358979323846264338327950288419716939937510
```

## Line count of `compute_pi.py`

146 lines.

## Self-assessed code clarity

**9 / 10** — small, single-file, extensively commented, with two
independent algorithms clearly separated into their own sections, a
narrow CLI, and a formatter that documents its truncation semantics.
