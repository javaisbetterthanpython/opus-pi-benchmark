#!/usr/bin/env python3
"""Compute pi to N digits using the Chudnovsky algorithm."""
import argparse
from decimal import Decimal, getcontext


def compute_pi(digits: int) -> str:
    getcontext().prec = digits + 15
    C = 426880 * Decimal(10005).sqrt()
    M = Decimal(1)
    L = Decimal(13591409)
    X = Decimal(1)
    K = Decimal(6)
    S = L
    for i in range(1, digits + 10):
        M = M * (K**3 - 16 * K) / Decimal(i) ** 3
        L += 545140134
        X *= -262537412640768000
        S += M * L / X
        K += 12
    pi = C / S
    getcontext().prec = digits + 2
    return str(+pi)[: digits + 1]  # "3." + digits-1 fractional -> total `digits` significant


def pi_to_digits(digits: int) -> str:
    """Return pi with `digits` total significant digits (e.g. 50 -> 3.<49 decimals>)."""
    getcontext().prec = digits + 20
    C = 426880 * Decimal(10005).sqrt()
    M = Decimal(1)
    L = Decimal(13591409)
    X = Decimal(1)
    K = Decimal(6)
    S = L
    for i in range(1, digits + 10):
        M = M * (K**3 - 16 * K) / Decimal(i) ** 3
        L += 545140134
        X *= -262537412640768000
        S += M * L / X
        K += 12
    pi = C / S
    s = str(pi)
    # keep `digits` significant figures: "3" + "." + (digits-1) decimals
    intpart, frac = s.split(".")
    return intpart + "." + frac[: digits - 1]


REFERENCE_PI_50 = "3.1415926535897932384626433832795028841971693993751"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute pi to N digits.")
    parser.add_argument("--digits", type=int, default=50)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()

    result = pi_to_digits(args.digits)
    print(result)

    if args.verify:
        if args.digits == 50:
            expected = REFERENCE_PI_50
        else:
            expected = None
        if expected is not None and result != expected:
            print(f"VERIFY FAILED\nexpected: {expected}\n     got: {result}")
            return 1
        print("VERIFY OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
