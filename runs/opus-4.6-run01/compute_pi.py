#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm."""

import argparse
import sys
from decimal import Decimal, getcontext


def factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def compute_pi_chudnovsky(num_digits: int) -> Decimal:
    """Compute π using the Chudnovsky series.

    The series converges at about 14 digits per term, so we need
    roughly num_digits/14 + 2 terms for safety.
    """
    getcontext().prec = num_digits + 20

    C = Decimal(640320)
    C3_OVER_24 = C ** 3 / 24
    DIGITS_PER_TERM = 14

    num_terms = num_digits // DIGITS_PER_TERM + 5

    total = Decimal(0)
    for k in range(num_terms):
        numerator = Decimal(factorial(6 * k)) * (13591409 + 545140134 * k)
        denominator = Decimal(factorial(3 * k)) * (Decimal(factorial(k)) ** 3) * (Decimal(-262537412640768000) ** k)
        total += Decimal(numerator) / Decimal(denominator)

    pi = Decimal(426880) * Decimal(10005).sqrt() / total
    return pi


def compute_pi_machin(num_digits: int) -> Decimal:
    """Independent check via Machin's formula: π/4 = 4·arctan(1/5) − arctan(1/239)."""
    getcontext().prec = num_digits + 20

    def arctan(x: Decimal, num_terms: int) -> Decimal:
        power = x
        result = power
        for n in range(1, num_terms):
            power *= -x * x
            result += power / (2 * n + 1)
        return result

    terms = num_digits + 50
    pi = 4 * (4 * arctan(Decimal(1) / Decimal(5), terms) - arctan(Decimal(1) / Decimal(239), terms))
    return pi


def format_pi(pi: Decimal, digits: int) -> str:
    getcontext().prec = digits + 20
    sign, coeff, exponent = pi.as_tuple()
    coeff_str = "".join(str(d) for d in coeff)

    int_part = coeff_str[0]
    frac_part = coeff_str[1:]

    if len(frac_part) < digits:
        frac_part = frac_part.ljust(digits, "0")
    else:
        frac_part = frac_part[:digits]

    return f"{int_part}.{frac_part}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute π to arbitrary precision")
    parser.add_argument("--digits", type=int, help="Number of decimal digits to print")
    parser.add_argument("--verify", action="store_true", help="Verify computation and exit 0/1")
    args = parser.parse_args()

    if args.verify:
        check_digits = 60
        pi_chud = compute_pi_chudnovsky(check_digits)
        pi_mach = compute_pi_machin(check_digits)

        s1 = format_pi(pi_chud, 50)
        s2 = format_pi(pi_mach, 50)

        if s1 == s2:
            print(f"PASS: Chudnovsky and Machin agree to 50 digits: {s1}")
            sys.exit(0)
        else:
            print(f"FAIL:\n  Chudnovsky: {s1}\n  Machin:     {s2}")
            sys.exit(1)

    elif args.digits is not None:
        pi = compute_pi_chudnovsky(args.digits + 10)
        print(format_pi(pi, args.digits))

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
