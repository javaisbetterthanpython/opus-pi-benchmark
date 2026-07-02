# Result

`compute_pi.py` computes pi to arbitrary precision using the Chudnovsky
algorithm (exact rational series accumulation plus a `Decimal` square root),
with no hard-coded digits or lookup tables.

## Usage

```bash
python3 compute_pi.py --digits 50
python3 compute_pi.py --verify
```

## Output

50 digits after the decimal point:

```
3.14159265358979323846264338327950288419716939937511
```

## Verification

`--verify` independently recomputes pi via Machin's formula
(`pi/4 = 4*arctan(1/5) - arctan(1/239)`) and compares it against the
Chudnovsky result to 50 decimal places.

```
OK: pi matches reference to 50 decimal places
```

Exit code: `0`
