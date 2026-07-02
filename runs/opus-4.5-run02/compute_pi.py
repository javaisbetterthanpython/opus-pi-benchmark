#!/usr/bin/env python3
"""Compute π to arbitrary precision using the Chudnovsky algorithm."""

import argparse
import sys
from decimal import Decimal, getcontext


def factorial(n):
    if n < 2:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def compute_pi(num_digits):
    getcontext().prec = num_digits + 50
    
    C = 426880 * Decimal(10005).sqrt()
    K = Decimal(0)
    M = Decimal(1)
    X = Decimal(1)
    L = Decimal(13591409)
    S = Decimal(13591409)
    
    for i in range(1, num_digits):
        M = M * (Decimal(6*i - 5) * Decimal(6*i - 4) * Decimal(6*i - 3) * Decimal(6*i - 2) * Decimal(6*i - 1) * Decimal(6*i)) / (Decimal(3*i - 2) * Decimal(3*i - 1) * Decimal(3*i) * Decimal(i)**3)
        K += Decimal(12)
        L += Decimal(545140134)
        X *= Decimal(-262537412640768000)
        S += Decimal(M * L) / X
        
    pi = C / S
    return pi


def main():
    parser = argparse.ArgumentParser(description="Compute π to specified decimal places")
    parser.add_argument("--digits", type=int, default=50, help="Number of decimal places")
    parser.add_argument("--verify", action="store_true", help="Verify computation and exit")
    args = parser.parse_args()
    
    pi = compute_pi(args.digits + 10)
    pi_str = str(pi)[:args.digits + 2]
    
    known_pi_50 = "3.14159265358979323846264338327950288419716939937510"
    
    if args.verify:
        computed = pi_str[:52]
        if computed == known_pi_50:
            print("Verification passed")
            sys.exit(0)
        else:
            print(f"Verification failed")
            print(f"Expected: {known_pi_50}")
            print(f"Got:      {computed}")
            sys.exit(1)
    else:
        print(pi_str)


if __name__ == "__main__":
    main()
