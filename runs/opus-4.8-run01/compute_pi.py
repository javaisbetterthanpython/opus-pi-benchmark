#!/usr/bin/env python3
"""Compute pi to arbitrary precision using the Chudnovsky algorithm.

No hard-coded digits of pi and no lookup tables are used; every digit is
derived numerically from the series and an integer square root.
"""

import argparse
import sys
from decimal import Decimal, getcontext
from fractions import Fraction


def integer_sqrt(n: int) -> int:
    """Return floor(sqrt(n)) for a non-negative integer using Newton's method."""
    if n < 0:
        raise ValueError("integer_sqrt requires a non-negative argument")
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def compute_pi(digits: int) -> Decimal:
    """Compute pi accurate to at least ``digits`` decimal places.

    Uses the Chudnovsky brothers' rapidly converging series, which yields
    roughly 14 correct decimal digits per term.
    """
    # Generous guard digits absorb rounding in the final square root / division.
    getcontext().prec = digits + 25

    # Number of series terms needed (~14.18 correct digits per term).
    terms = digits // 14 + 3

    # Accumulate the series sum exactly using rational arithmetic so that no
    # precision is lost in the term-to-term recurrence.
    m = Fraction(1)
    k_const = 6
    x = 1
    l = 13591409
    s = Fraction(l)
    for i in range(1, terms):
        m *= Fraction(k_const ** 3 - 16 * k_const, i ** 3)
        l += 545140134
        x *= -262537412640768000  # -(640320 ** 3)
        k_const += 12
        s += m * l / x

    # pi = 426880 * sqrt(10005) / S, with S kept as an exact fraction.
    c = 426880 * Decimal(10005).sqrt()
    pi = c * Decimal(s.denominator) / Decimal(s.numerator)

    # Round to the requested number of decimal places.
    getcontext().prec = digits + 2
    quant = Decimal(1).scaleb(-digits)
    return (+pi).quantize(quant)


def reference_pi(digits: int) -> Decimal:
    """Independently derive pi via a Machin-like arctan series for verification."""
    getcontext().prec = digits + 25

    def arctan_inverse(x: int) -> Decimal:
        """Compute arctan(1/x) using its Taylor series."""
        total = Decimal(0)
        term = Decimal(1) / Decimal(x)
        x_squared = Decimal(x * x)
        n = 1
        sign = 1
        while True:
            delta = term / n
            if delta == 0:
                break
            total += sign * delta
            term /= x_squared
            sign = -sign
            n += 2
        return total

    # Machin's formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    pi = 4 * (4 * arctan_inverse(5) - arctan_inverse(239))

    getcontext().prec = digits + 2
    quant = Decimal(1).scaleb(-digits)
    return (+pi).quantize(quant)


def format_pi(digits: int) -> str:
    """Return pi formatted as ``3.<digits digits>``."""
    value = compute_pi(digits)
    return f"{value:.{digits}f}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Compute pi to many decimal places.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--digits",
        type=int,
        metavar="N",
        help="print pi with exactly N digits after the decimal point",
    )
    group.add_argument(
        "--verify",
        action="store_true",
        help="recompute pi and check it against an independent reference",
    )
    args = parser.parse_args(argv)

    if args.verify:
        digits = 50
        computed = compute_pi(digits)
        reference = reference_pi(digits)
        if computed == reference:
            print(f"OK: pi matches reference to {digits} decimal places")
            return 0
        print("FAIL: computed pi does not match reference", file=sys.stderr)
        print(f"  computed : {computed:.{digits}f}", file=sys.stderr)
        print(f"  reference: {reference:.{digits}f}", file=sys.stderr)
        return 1

    if args.digits is not None:
        if args.digits < 1:
            parser.error("--digits must be a positive integer")
        print(format_pi(args.digits))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
