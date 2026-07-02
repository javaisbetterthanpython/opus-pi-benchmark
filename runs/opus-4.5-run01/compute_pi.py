#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm."""

import argparse
import sys
from decimal import Decimal, getcontext


def factorial(n: int) -> int:
    """Compute n! iteratively."""
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def chudnovsky_pi(num_digits: int) -> Decimal:
    """
    Compute π using the Chudnovsky algorithm.
    
    The Chudnovsky algorithm converges extremely fast, adding about 14 digits
    per term. Formula:
    1/π = 12 * Σ ((-1)^k * (6k)! * (13591409 + 545140134k)) / ((3k)! * (k!)^3 * 640320^(3k+3/2))
    """
    getcontext().prec = num_digits + 50
    
    C = 426880 * Decimal(10005).sqrt()
    S = Decimal(0)
    
    iterations = num_digits // 14 + 10
    
    for k in range(iterations):
        num = Decimal(factorial(6 * k)) * (13591409 + 545140134 * k)
        denom = Decimal(factorial(3 * k)) * Decimal(factorial(k) ** 3) * Decimal(-262537412640768000) ** k
        S += num / denom
    
    pi = C / S
    return pi


def compute_pi_machin(num_digits: int) -> Decimal:
    """
    Compute π using Machin's formula as verification.
    
    π/4 = 4*arctan(1/5) - arctan(1/239)
    """
    getcontext().prec = num_digits + 50
    
    def arctan(x: Decimal, num_terms: int) -> Decimal:
        power = x
        result = x
        for n in range(1, num_terms):
            power *= -x * x
            result += power / (2 * n + 1)
        return result
    
    terms = num_digits * 2
    one = Decimal(1)
    pi = 4 * (4 * arctan(one / 5, terms) - arctan(one / 239, terms))
    return pi


def format_pi(pi: Decimal, digits: int) -> str:
    """Format π with exactly the specified number of decimal places."""
    getcontext().prec = digits + 10
    pi_str = str(pi)
    if '.' in pi_str:
        integer_part, decimal_part = pi_str.split('.')
        decimal_part = decimal_part[:digits]
        decimal_part = decimal_part.ljust(digits, '0')
        return f"{integer_part}.{decimal_part}"
    return pi_str


def verify_pi() -> bool:
    """Verify π computation by comparing two independent algorithms."""
    digits = 60
    
    pi_chudnovsky = chudnovsky_pi(digits)
    pi_machin = compute_pi_machin(digits)
    
    chud_str = format_pi(pi_chudnovsky, 50)
    machin_str = format_pi(pi_machin, 50)
    
    return chud_str == machin_str


def main():
    parser = argparse.ArgumentParser(description="Compute π to arbitrary precision")
    parser.add_argument("--digits", type=int, help="Number of decimal digits to display")
    parser.add_argument("--verify", action="store_true", help="Verify computation against independent method")
    
    args = parser.parse_args()
    
    if args.verify:
        if verify_pi():
            print("Verification passed: Chudnovsky and Machin formulas agree to 50 digits")
            sys.exit(0)
        else:
            print("Verification failed: algorithms disagree")
            sys.exit(1)
    elif args.digits is not None:
        pi = chudnovsky_pi(args.digits + 10)
        print(format_pi(pi, args.digits))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
