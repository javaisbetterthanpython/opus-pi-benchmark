# compute_pi Result

## Command

```
python3 compute_pi.py --digits 50 --verify
```

## Output

```
3.14159265358979323846264338327950288419716939937510
```

Verification: `OK: matches reference` (exit code `0`).

## Approach

`compute_pi.py` uses the Chudnovsky series with Python's `decimal.Decimal`
at extra precision (`digits + 20`), then rounds the final quotient to the
requested precision. `--verify` compares the formatted string against a
100-digit reference value of pi.
