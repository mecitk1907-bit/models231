# ModelCompare

An offline, dependency-free Python CLI for estimating and comparing LLM API token costs. It helps developers compare hypothetical workloads across providers using their own pricing figures, without sending prompts, API keys, or data to external services.

## Requirements

Python 3. No installation or external packages required.

## Quick start

Download `modelcompare.py` or clone this repository. Run:

```sh
python modelcompare.py --input 1500 --output 500 --requests 1000 --model "Example A,1.5,6" --model "Example B,2,4"
```

Each model is specified as name, input price and output price in USD per million tokens. Example prices are fictional. The CLI ranks estimated total costs and shows the difference versus the cheapest option. Actual bills can differ due to caching, taxes, tool calls and other charges.

## Tests

```sh
python modelcompare.py --self-test
```

## Status and license

Initial AI-assisted implementation, published December 2026. No established user base or downstream integrations yet. Feedback and contributions are welcome. The code is MIT-licensed; the full license is included in the source file.
