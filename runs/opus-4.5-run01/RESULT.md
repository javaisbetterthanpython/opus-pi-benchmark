# π Computation Results

## Algorithm

**Chudnovsky Algorithm**

The Chudnovsky algorithm is a fast method for computing π, discovered by the Chudnovsky brothers in 1988. It is based on Ramanujan's π formulas and converges extremely quickly—each term adds approximately 14 correct decimal digits. The algorithm computes a rapidly converging infinite series: 1/π = 12 × Σ ((-1)^k × (6k)! × (13591409 + 545140134k)) / ((3k)! × (k!)³ × 640320^(3k+3/2)). This makes it one of the most efficient algorithms for computing π to millions or billions of digits. Our implementation uses Python's `decimal` module for arbitrary-precision arithmetic.

## How to Run

```bash
# Print π with 50 decimal places
python3 compute_pi.py --digits 50

# Verify computation against Machin's formula
python3 compute_pi.py --verify
```

## Output from `--digits 50`

```
3.14159265358979323846264338327950288419716939937510
```

## Metrics

- **Line count of compute_pi.py:** 111 lines
- **Self-assessed code clarity:** 8/10

The code is well-structured with clear function separation, docstrings explaining each algorithm, and straightforward logic. Minor improvements could include more inline comments in the mathematical computations and consolidating the two algorithms into a more unified interface.
