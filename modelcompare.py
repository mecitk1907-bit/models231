#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""ModelCompare: compare estimated LLM API usage costs offline.

Usage:
  python modelcompare.py --input 1500 --output 500 --requests 1000 \
    --model "Example A,1.5,6" --model "Example B,2,4"
  python modelcompare.py --self-test

Model format: name,input_price,output_price (USD per million tokens).
Example rates are fictional. Enter current rates from your providers.
The calculation excludes caching, taxes, tool calls, and other charges.
No packages, API keys, or network access are required.

MIT License

Copyright (c) 2026 models231 contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
import argparse
from decimal import Decimal, InvalidOperation

MILLION = Decimal(1_000_000)


def nonnegative_int(value):
    n = int(value)
    if n < 0:
        raise argparse.ArgumentTypeError("must be nonnegative")
    return n


def parse_model(value):
    try:
        name, input_rate, output_rate = value.rsplit(",", 2)
        rates = Decimal(input_rate), Decimal(output_rate)
        if not name.strip() or not all(r.is_finite() and r >= 0 for r in rates):
            raise ValueError
        return name.strip(), *rates
    except (ValueError, InvalidOperation):
        raise argparse.ArgumentTypeError("expected name,nonnegative input rate,nonnegative output rate")


def estimate(input_tokens, output_tokens, requests, input_rate, output_rate):
    return requests * (input_tokens * input_rate + output_tokens * output_rate) / MILLION


def self_test():
    assert estimate(1000, 500, 1000, Decimal("2"), Decimal("4")) == Decimal("4")
    assert estimate(0, 0, 100, Decimal("2"), Decimal("4")) == 0
    assert estimate(100, 100, 0, Decimal("2"), Decimal("4")) == 0
    assert parse_model("Example,1.5,4") == ("Example", Decimal("1.5"), Decimal("4"))
    for value in ("X,-1,2", "X,NaN,1", "X,inf,2", "missing"):
        try:
            parse_model(value)
        except argparse.ArgumentTypeError:
            continue
        raise AssertionError("Invalid model accepted: " + value)
    print("All self-tests passed.")


def main():
    parser = argparse.ArgumentParser(description="Compare LLM token cost estimates in USD.")
    parser.add_argument("--input", type=nonnegative_int, default=1000, help="Input tokens per request")
    parser.add_argument("--output", type=nonnegative_int, default=500, help="Output tokens per request")
    parser.add_argument("--requests", type=nonnegative_int, default=1000, help="Number of requests")
    parser.add_argument("--model", action="append", type=parse_model, help="Name,input USD/M,output USD/M; repeat")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.model:
        parser.error("Provide at least one --model name,input_rate,output_rate")
    estimates = sorted(
        (estimate(args.input, args.output, args.requests, i, o), name)
        for name, i, o in args.model
    )
    print(f"Estimated cost for {args.requests:,} requests (USD)")
    print(f"{'Model':32} {'Total':>14} {'Extra vs cheapest':>20}")
    cheapest = estimates[0][0]
    for cost, name in estimates:
        print(f"{name:32} {cost:14,.6f} {cost-cheapest:20,.6f}")
    print("Token estimate only; verify actual provider billing.")


if __name__ == "__main__":
    main()
