# Compute Pi - Results

## Algorithm

Uses the **Chudnovsky algorithm**, one of the fastest known algorithms for computing π. It converges at approximately 14 digits per iteration, using the formula:

```
1/π = 12 Σ ((-1)^k (6k)! (13591409 + 545140134k)) / ((3k)! (k!)^3 640320^(3k+3/2))
```

Implemented using Python's `decimal` module for arbitrary precision arithmetic.

## Run Instructions

```bash
# Compute π to 50 decimal places (default)
python3 compute_pi.py --digits 50

# Verify computation against known value
python3 compute_pi.py --verify
```

## Sample Output

```
$ python3 compute_pi.py --digits 50
3.14159265358979323846264338327950288419716939937510

$ python3 compute_pi.py --verify
Verification passed
```

## Metrics

- **Line count**: 65 lines
- **Clarity**: 8/10 — Clean structure, well-documented algorithm, standard library only. Could benefit from more inline comments explaining the Chudnovsky constants.
