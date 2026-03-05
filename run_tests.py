"""
run_tests.py — CLI runner for SQL_pytest test suite.

Usage examples:
  python run_tests.py                        # run all tests
  python run_tests.py --suite products       # run a named suite (uses -m marker)
  python run_tests.py --suite orders         # run orders suite
  python run_tests.py --suite schema products orders  # multiple suites
  python run_tests.py --smoke                # run only smoke tests
  python run_tests.py --test test_row_counts # run a single test by name
  python run_tests.py --list                 # list all suites and tests
  python run_tests.py -v                     # verbose (applies to all modes)
"""

import argparse
import subprocess
import sys

# ---------------------------------------------------------------------------
# Suite definitions — map suite name → list of test function names
# ---------------------------------------------------------------------------
SUITES: dict[str, list[str]] = {
    "schema": [
        "test_tables_exist",
        "test_row_counts",
    ],
    "products": [
        "test_no_negative_prices",
        "test_products_have_category",
        "test_most_expensive_product",
    ],
    "orders": [
        "test_all_orders_have_details",
        "test_order_quantities_positive",
        "test_total_revenue",
        "test_orders_reference_valid_customers",
        "test_orders_reference_valid_employees",
    ],
    "customers": [
        "test_customers_have_country",
        "test_top_customer_by_orders",
    ],
    "categories": [
        "test_all_categories_have_products",
        "test_suppliers_have_country",
    ],
}

TEST_FILE = "test_queries.py"


SMOKE_TESTS = [
    "test_tables_exist",
    "test_no_negative_prices",
    "test_all_orders_have_details",
    "test_customers_have_country",
    "test_all_categories_have_products",
]


def list_all() -> None:
    print("Available suites and their tests:\n")
    for suite, tests in SUITES.items():
        print(f"  [{suite}]  (marker: @pytest.mark.{suite})")
        for t in tests:
            smoke_tag = "  [smoke]" if t in SMOKE_TESTS else ""
            print(f"    - {t}{smoke_tag}")
    print()
    all_tests = [t for tests in SUITES.values() for t in tests]
    print(f"Total: {len(all_tests)} tests across {len(SUITES)} suites")
    print(f"Smoke: {len(SMOKE_TESTS)} tests  (run with --smoke)")


def build_pytest_args(
    suites: list[str] | None,
    tests: list[str] | None,
    smoke: bool,
    verbose: bool,
    extra: list[str],
) -> list[str]:
    """Translate suite/test/smoke selections into pytest arguments."""
    args = [sys.executable, "-m", "pytest", TEST_FILE]

    if smoke:
        # Use the registered marker expression
        args += ["-m", "smoke"]
    elif suites:
        for suite in suites:
            if suite not in SUITES:
                print(f"ERROR: Unknown suite '{suite}'. Run --list to see available suites.")
                sys.exit(1)
        # Combine multiple suites with 'or' into a single marker expression
        marker_expr = " or ".join(suites)
        args += ["-m", marker_expr]
    elif tests:
        # Individual test names → node IDs
        args = [sys.executable, "-m", "pytest"]
        args += [f"{TEST_FILE}::{t}" for t in tests]

    if verbose:
        args.append("-v")
    args += extra
    return args


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run SQL pytest tests by suite or individual test name.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--suite", "-s",
        nargs="+",
        metavar="SUITE",
        help=f"Suite(s) to run. Choices: {', '.join(SUITES)}",
    )
    parser.add_argument(
        "--test", "-t",
        nargs="+",
        metavar="TEST",
        help="Individual test function name(s) to run (e.g. test_row_counts)",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run only smoke tests (first test from each suite, marker: smoke)",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all suites and tests, then exit",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Pass -v to pytest for detailed output",
    )
    # Any unknown args are forwarded directly to pytest (e.g. --tb=short, -x)
    known, extra = parser.parse_known_args()

    if known.list:
        list_all()
        sys.exit(0)

    args = build_pytest_args(
        suites=known.suite,
        tests=known.test,
        smoke=known.smoke,
        verbose=known.verbose,
        extra=extra,
    )

    print("Running:", " ".join(args[2:]))  # skip `python -m`
    print("-" * 60)
    result = subprocess.run(args)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()