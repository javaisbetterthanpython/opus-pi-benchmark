#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm."""

import argparse
from decimal import Decimal, getcontext


def factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def compute_pi(digits: int) -> Decimal:
    getcontext().prec = digits + 20
    C = 426880 * Decimal(10005).sqrt()
    K = Decimal(0)
    M = Decimal(1)
    X = Decimal(1)
    L = Decimal(13591409)
    S = Decimal(13591409)

    for k in range(1, digits):
        M = M * (Decimal(6 * k - 5) * Decimal(6 * k - 4) * Decimal(6 * k - 3) *
                 Decimal(6 * k - 2) * Decimal(6 * k - 1) * Decimal(6 * k)) / \
            (Decimal(3 * k - 2) * Decimal(3 * k - 1) * Decimal(3 * k) *
             Decimal(k) ** 3)
        M = M / Decimal(-262537412640768000)
        L += 545140134
        S += M * L

    pi = C / S
    return +pi


def main():
    parser = argparse.ArgumentParser(description="Compute π to N decimal places")
    parser.add_argument("--digits", type=int, default=50, help="Decimal places")
    parser.add_argument("--verify", action="store_true", help="Verify result")
    args = parser.parse_args()

    pi = compute_pi(args.digits)
    pi_str = str(pi)[:args.digits + 2]

    if args.verify:
        expected = "3.14159265358979323846264338327950288419716939937510"
        if pi_str == expected[:args.digits + 2]:
            print("OK")
            return 0
        else:
            print(f"FAIL: {pi_str}")
            return 1
    else:
        print(pi_str)
        return 0


if __name__ == "__main__":
    exit(main())
