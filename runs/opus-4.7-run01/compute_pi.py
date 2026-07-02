#!/usr/bin/env python3
"""Compute pi to arbitrary precision.

Primary algorithm:      Chudnovsky series (fast, ~14 digits per term).
Verification algorithm: Machin's formula  pi = 16*arctan(1/5) - 4*arctan(1/239),
                        evaluated via a Taylor series in exact integer
                        arithmetic and then converted to Decimal.

Both algorithms are implemented from scratch here; no lookup tables or
hard-coded digit strings of pi are used.
"""
from __future__ import annotations

import argparse
import sys
from decimal import Decimal, getcontext


# ---------------------------------------------------------------------------
# Primary algorithm: Chudnovsky
# ---------------------------------------------------------------------------
def chudnovsky_pi(digits: int) -> Decimal:
    """Return pi accurate to at least ``digits`` decimal places."""
    guard = 20
    getcontext().prec = digits + guard

    # C = 426880 * sqrt(10005)
    c = Decimal(426880) * Decimal(10005).sqrt()

    m = Decimal(1)            # M_k = (6k)! / ((3k)! (k!)^3)
    l = Decimal(13591409)     # L_k = 545140134 k + 13591409
    x = Decimal(1)            # X_k = (-262537412640768000)^k
    s = l                     # partial sum, starts with k=0 term

    # Each Chudnovsky term contributes ~14.18 digits; keep some slack.
    terms = digits // 14 + 3
    for k in range(1, terms):
        # M_k = M_{k-1} * 8 * (6k-5)(6k-3)(6k-1) / k^3
        m *= Decimal((6 * k - 5) * (6 * k - 3) * (6 * k - 1) * 8)
        m /= Decimal(k) ** 3
        l += 545140134
        x *= -262537412640768000
        s += (m * l) / x

    return c / s


# ---------------------------------------------------------------------------
# Verification algorithm: Machin's formula via integer-arithmetic arctan
# ---------------------------------------------------------------------------
def _arctan_reciprocal_int(n: int, prec_digits: int) -> int:
    """Return floor(10**prec_digits * arctan(1/n)) via Taylor series.

    Uses only Python big integers, so it is completely independent from
    the Decimal-based Chudnovsky path above.
    """
    scale = 10 ** prec_digits
    n_sq = n * n
    term = scale // n            # first term: (1/n) scaled
    total = term
    k = 1
    sign = -1
    while term:
        term //= n_sq            # next power (1/n)^(2k+1) / (1/n)^(2k-1)
        total += sign * (term // (2 * k + 1))
        sign = -sign
        k += 1
    return total


def machin_pi(digits: int) -> Decimal:
    """Return pi accurate to at least ``digits`` decimal places via Machin."""
    guard = 20
    prec_int = digits + guard
    a = _arctan_reciprocal_int(5, prec_int)
    b = _arctan_reciprocal_int(239, prec_int)
    pi_scaled = 16 * a - 4 * b   # exact integer
    getcontext().prec = digits + guard
    return Decimal(pi_scaled) / (Decimal(10) ** prec_int)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def format_pi(pi_value: Decimal, digits: int) -> str:
    """Format ``pi_value`` as '3.<digits>' truncated to ``digits`` decimals."""
    getcontext().prec = max(getcontext().prec, digits + 5)
    shifted = pi_value.scaleb(digits)          # exponent shift, no rounding
    truncated = int(shifted)                   # floor toward zero
    s = str(truncated)
    # Expect exactly digits+1 characters starting with '3'.
    if len(s) != digits + 1:
        raise RuntimeError(
            f"unexpected pi length: got {len(s)} chars, want {digits + 1}"
        )
    return s[0] + "." + s[1:]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def cmd_digits(digits: int) -> int:
    if digits < 1:
        print("--digits must be >= 1", file=sys.stderr)
        return 2
    pi_value = chudnovsky_pi(digits)
    print(format_pi(pi_value, digits))
    return 0


def cmd_verify(digits: int = 60) -> int:
    a = format_pi(chudnovsky_pi(digits), digits)
    b = format_pi(machin_pi(digits), digits)
    if a != b:
        print("verification FAILED — algorithms disagree", file=sys.stderr)
        print(f"  chudnovsky: {a}", file=sys.stderr)
        print(f"  machin:     {b}", file=sys.stderr)
        return 1
    print(f"OK: Chudnovsky and Machin agree on all {digits} decimal digits.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compute pi to N decimal places using the Chudnovsky algorithm.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--digits",
        type=int,
        help="Print pi truncated to this many decimal places.",
    )
    group.add_argument(
        "--verify",
        action="store_true",
        help="Cross-check pi against an independent algorithm (Machin's formula).",
    )
    args = parser.parse_args(argv)

    if args.verify:
        return cmd_verify(60)
    return cmd_digits(args.digits)


if __name__ == "__main__":
    raise SystemExit(main())
