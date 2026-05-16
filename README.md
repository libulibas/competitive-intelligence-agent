# competitive-intelligence-agent

Monitors competitor web pages, summarizes changes vs the last snapshot, and emails alerts.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Usage

```bash
python ci_agent.py https://competitor.com/pricing
```


## Model

`claude-sonnet-4-20250514` (Anthropic Python SDK).

## License

MIT
