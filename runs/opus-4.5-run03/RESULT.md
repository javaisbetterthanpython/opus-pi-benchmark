# compute_pi.py Results

## Algorithm
Chudnovsky algorithm — a fast-converging series for 1/π discovered in 1988. Each iteration produces approximately 14 digits of precision.

## Run Instructions
```bash
python3 compute_pi.py --digits 50    # Output π to 50 decimal places
python3 compute_pi.py --verify       # Verify correctness (exit 0 on success)
```

## Sample Output
```
3.14159265358979323846264338327950288419716939937510
```

## Line Count
60 lines

## Clarity
8/10 — Clean structure with typed hints, docstring, and separated concerns. The Chudnovsky series coefficients could benefit from comments explaining the mathematical derivation.
