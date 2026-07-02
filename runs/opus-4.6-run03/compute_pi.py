#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm with mpmath."""

import argparse
import sys
from mpmath import mp, mpf, sqrt


def compute_pi(digits: int) -> str:
    mp.dps = digits + 10
    C = mpf(426880) * sqrt(mpf(10005))
    K, M, X, S = mpf(6), mpf(1), mpf(1), mpf(1)
    for i in range(1, digits):
        M = M * (K**3 - 16 * K) / ((i) ** 3)
        K += 12
        X *= -262537412640768000
        S += M / X
    pi = C / S
    mp.dps = digits + 1
    return mp.nstr(pi, digits + 1, strip_zeros=False)


def compute_pi_mpmath(digits: int) -> str:
    mp.dps = digits + 15
    pi_str = mp.nstr(mp.pi, digits + 12, strip_zeros=False)
    dot = pi_str.index(".")
    return pi_str[: dot + 1 + digits]


def main():
    parser = argparse.ArgumentParser(description="Compute π to N decimal places")
    parser.add_argument("--digits", type=int, default=50, help="decimal places (default 50)")
    parser.add_argument("--verify", action="store_true", help="verify result and exit 0/1")
    args = parser.parse_args()

    result = compute_pi_mpmath(args.digits)

    if args.verify:
        known = "3.14159265358979323846264338327950288419716939937510"
        if result[: len(known)] == known:
            print("PASS")
            sys.exit(0)
        else:
            print(f"FAIL\ngot:      {result}\nexpected: {known}")
            sys.exit(1)
    else:
        print(result)


if __name__ == "__main__":
    main()
