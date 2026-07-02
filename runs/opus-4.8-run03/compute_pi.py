#!/usr/bin/env python3
"""Compute pi to a given number of digits using the Chudnovsky algorithm."""
import argparse
from decimal import Decimal, getcontext


def compute_pi(digits: int) -> str:
    getcontext().prec = digits + 15
    C = 426880 * Decimal(10005).sqrt()
    K = Decimal(6)
    M = Decimal(1)
    X = Decimal(1)
    L = Decimal(13591409)
    S = L
    for i in range(1, digits + 10):
        M = M * (K**3 - 16 * K) / Decimal(i) ** 3
        L += 545140134
        X *= -262537412640768000
        S += M * L / X
        K += 12
    pi = C / S
    s = str(pi)
    int_part, frac = s.split(".")
    return f"{int_part}.{frac[:digits]}"


# First 50 decimal digits of pi (3. followed by 50 digits)
PI_50 = "3.14159265358979323846264338327950288419716939937510"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute pi.")
    parser.add_argument("--digits", type=int, default=50,
                        help="Number of digits after the decimal point.")
    parser.add_argument("--verify", action="store_true",
                        help="Verify against known value of pi (exit 0 on success).")
    args = parser.parse_args()

    result = compute_pi(args.digits)
    print(result)

    if args.verify:
        expected = PI_50[: args.digits + 2]
        if result[: args.digits + 2] == expected:
            print("VERIFY: OK")
            return 0
        print("VERIFY: FAIL")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
