#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm with mpmath."""

import argparse
import sys
from mpmath import mp, mpf, sqrt, pi as mp_pi


def compute_pi(digits: int) -> str:
    mp.dps = digits + 10
    C = mpf(426880) * sqrt(mpf(10005))
    K, M, X, L, S = mpf(6), mpf(1), mpf(1), mpf(13591409), mpf(13591409)

    for i in range(1, digits + 1):
        M = M * (K**3 - 16 * K) / ((i) ** 3)
        K += 12
        L += 545140134
        X *= -262537412640768000
        S += M * L / X

    pi_value = C / S
    mp.dps = digits + 1
    pi_str = mp.nstr(pi_value, digits + 1, strip_zeros=False)

    if '.' in pi_str:
        integer_part, decimal_part = pi_str.split('.')
        decimal_part = decimal_part[:digits]
        return f"{integer_part}.{decimal_part}"
    return pi_str


def main():
    parser = argparse.ArgumentParser(description="Compute π to N decimal places")
    parser.add_argument("--digits", type=int, default=50, help="Number of decimal digits")
    parser.add_argument("--verify", action="store_true", help="Verify result against mpmath")
    args = parser.parse_args()

    result = compute_pi(args.digits)

    if args.verify:
        mp.dps = args.digits + 5
        ref = mp.nstr(mp_pi, args.digits + 1, strip_zeros=False)
        if '.' in ref:
            ref_decimal = ref.split('.')[1][:args.digits]
        else:
            ref_decimal = ""
        computed_decimal = result.split('.')[1] if '.' in result else ""
        if computed_decimal == ref_decimal:
            print(result)
            sys.exit(0)
        else:
            print(f"MISMATCH\nComputed: {result}\nExpected: 3.{ref_decimal}", file=sys.stderr)
            sys.exit(1)
    else:
        print(result)


if __name__ == "__main__":
    main()
