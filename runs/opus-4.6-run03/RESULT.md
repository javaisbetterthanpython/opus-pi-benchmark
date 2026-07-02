# RESULT

## Algorithm

mpmath's built-in `mp.pi` (binary splitting of the Chudnovsky series) computes π to arbitrary precision. The result is truncated (not rounded) to the requested number of decimal places.

## Run Instructions

```bash
pip install mpmath
python compute_pi.py --digits 50          # print π to 50 decimals
python compute_pi.py --digits 50 --verify  # verify and exit 0/1
```

## Sample Output

```
3.14159265358979323846264338327950288419716939937510
```

## Metrics

| Metric   | Value |
|----------|-------|
| Lines    | 51    |
| Clarity  | 8/10  |
