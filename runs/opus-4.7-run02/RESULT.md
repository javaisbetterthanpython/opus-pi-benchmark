# compute_pi.py

Computes pi to N significant digits using `mpmath`.

## Usage

```bash
python3 compute_pi.py --digits 50
python3 compute_pi.py --digits 50 --verify
```

## Output (--digits 50)

```
3.1415926535897932384626433832795028841971693993751
```

## Verification

`python3 compute_pi.py --digits 50 --verify` prints `OK` and exits `0`.
The computed value is compared against a hard-coded 100-digit reference of pi.

## Requirements

- Python 3
- `mpmath` (tested with 1.4.1)
