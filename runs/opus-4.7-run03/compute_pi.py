#!/usr/bin/env python3
"""Compute pi to a given number of digits using the Chudnovsky algorithm."""
from __future__ import annotations

import argparse
import sys
from decimal import Decimal, getcontext


PI_REFERENCE_100 = (
    "3."
    "1415926535897932384626433832795028841971693993751"
    "05820974944592307816406286208998628034825342117067"
)


def compute_pi(digits: int) -> Decimal:
    """Compute pi to `digits` digits after the decimal point using Chudnovsky."""
    if digits < 1:
        raise ValueError("digits must be >= 1")

    getcontext().prec = digits + 20

    C = 426880 * Decimal(10005).sqrt()
    M = Decimal(1)
    L = Decimal(13591409)
    X = Decimal(1)
    K = Decimal(6)
    S = L

    terms = digits // 14 + 2
    for i in range(1, terms):
        M = M * ((K ** 3) - 16 * K) / Decimal(i) ** 3
        L += 545140134
        X *= -262537412640768000
        S += M * L / X
        K += 12

    pi = C / S
    getcontext().prec = digits + 2
    return +pi


def format_pi(pi: Decimal, digits: int) -> str:
    """Return pi truncated to `digits` digits after the decimal point."""
    s = format(pi, "f")
    if "." not in s:
        s += "." + "0" * digits
        return s
    intp, frac = s.split(".", 1)
    frac = (frac + "0" * digits)[:digits]
    return f"{intp}.{frac}"


def verify(pi_str: str, digits: int) -> bool:
    """Verify computed pi matches the reference for the requested digits."""
    ref = PI_REFERENCE_100
    if digits > len(ref) - 2:
        raise ValueError(
            f"verification only supported up to {len(ref) - 2} digits"
        )
    return pi_str[: digits + 2] == ref[: digits + 2]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute pi to N digits.")
    parser.add_argument("--digits", type=int, default=50,
                        help="digits after the decimal point (default: 50)")
    parser.add_argument("--verify", action="store_true",
                        help="verify against a known reference value")
    args = parser.parse_args(argv)

    pi = compute_pi(args.digits)
    pi_str = format_pi(pi, args.digits)
    print(pi_str)

    if args.verify:
        if verify(pi_str, args.digits):
            print("OK: matches reference", file=sys.stderr)
            return 0
        print("FAIL: does not match reference", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
