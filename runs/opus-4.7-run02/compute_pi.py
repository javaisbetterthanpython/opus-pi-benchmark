#!/usr/bin/env python3
"""Compute pi to N digits using mpmath and optionally verify."""
import argparse
import sys
from mpmath import mp


REFERENCE_PI_100 = (
    "3.1415926535897932384626433832795028841971693993751"
    "05820974944592307816406286208998628034825342117068"
)


def compute_pi(digits: int) -> str:
    mp.dps = digits + 5
    pi_str = mp.nstr(mp.pi, digits, strip_zeros=False)
    if "." in pi_str:
        int_part, frac_part = pi_str.split(".", 1)
        frac_part = (frac_part + "0" * digits)[: digits - 1]
        pi_str = f"{int_part}.{frac_part}"
    return pi_str


def verify(digits: int) -> bool:
    computed = compute_pi(digits)
    expected = REFERENCE_PI_100[: len(computed)]
    return computed == expected


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute pi to N digits.")
    parser.add_argument("--digits", type=int, default=50, help="Total significant digits.")
    parser.add_argument("--verify", action="store_true", help="Verify against reference and exit.")
    args = parser.parse_args()

    if args.digits < 1 or args.digits > 100:
        print("digits must be between 1 and 100", file=sys.stderr)
        return 2

    if args.verify:
        ok = verify(args.digits)
        print("OK" if ok else "MISMATCH")
        return 0 if ok else 1

    print(compute_pi(args.digits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
