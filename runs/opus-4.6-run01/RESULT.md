# Result — compute_pi.py

## Algorithm

**Chudnovsky algorithm** — A rapidly converging generalized hypergeometric series discovered by the Chudnovsky brothers in 1988. Each term of the series adds roughly 14 digits of precision, making it one of the fastest known algorithms for computing π. The implementation uses Python's `decimal` module for arbitrary-precision arithmetic. Verification is performed independently via Machin's formula (π/4 = 4·arctan(1/5) − arctan(1/239)), which uses a completely separate mathematical identity to cross-check the result.

## How to run

```bash
# Print π to 50 decimal places
python3 compute_pi.py --digits 50

# Verify correctness (exits 0 on success)
python3 compute_pi.py --verify
```

## Output from `--digits 50`

```
3.14159265358979323846264338327950288419716939937510
```

## Line count

104 lines

## Code clarity

**8/10** — Clean separation of concerns: two independent algorithms, a formatting helper, and a CLI entry point. Variable names match the mathematical notation. Could be improved with binary splitting for performance at very high digit counts.
