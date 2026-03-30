# zen-Scope-utils

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Status: Active](https://img.shields.io/badge/Status-Active-success.svg)](#)

**zen-Scope-utils** is a comprehensive multi-chain DeFi analytics and gas price monitoring utility. It analyzes real-time gas prices, token prices, and Total Value Locked (TVL) across Celo, zkSync, and Polygon networks with configurable thresholds and concurrent request handling.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Example Output](#example-output)
- [CLI Commands](#cli-commands)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Multi-chain Gas Monitoring**: Real-time gas price tracking for Celo, zkSync, and Polygon
- **Token Price Analysis**: Live token price data from CoinGecko API
- **TVL Tracking**: Protocol-level TVL aggregation via DefiLlama
- **Threshold Alerts**: Configurable gas price and TVL threshold notifications
- **Concurrent Processing**: ThreadPoolExecutor for parallel API requests
- **Robust Error Handling**: Automatic retry logic with exponential backoff
- **Comprehensive Logging**: File and console logging with configurable levels
- **JSON Export**: Structured data export for downstream integration
- **CLI Interface**: Command-line tool for easy integration into workflows

## Architecture

```
zen-Scope-utils/
├── main.py              # Core analytics engine
├── utils.py             # Utility functions and helpers
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── setup.py             # Package setup configuration
├── Dockerfile           # Container build specification
├── README.md            # This file
├── LICENSE              # MIT License
└── .gitignore           # Git exclusions
```

### Data Flow

1. **API Layer**: CoinGecko and DefiLlama endpoints provide raw blockchain data
2. **Processing**: Concurrent request handling with session management and retries
3. **Analysis**: Gas price aggregation, token price parsing, TVL calculation
4. **Output**: JSON export, threshold evaluation, logging, and console display

## Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- Internet connection for API access

### From Source

```bash
git clone https://github.com/yourusername/zen-Scope-utils.git
cd zen-Scope-utils
pip install -r requirements.txt
pip install -e .
```

### Docker Installation

```bash
docker build -t zen-scope-utils:latest .
docker run --rm zen-scope-utils:latest --help
```

## Configuration

Create a `config.py` file in the project root with your settings:

```python
# Network Configuration
NETWORKS = {
    'celo': {'rpc': 'https://forno.celo.org', 'chain_id': 42220},
    'polygon': {'rpc': 'https://polygon-rpc.com', 'chain_id': 137},
    'zksync': {'rpc': 'https://mainnet.era.zksync.io', 'chain_id': 324}
}

# API Endpoints
COINGECKO_API_URL = 'https://api.coingecko.com/api/v3'
DEFI_LLAMA_API_URL = 'https://api.llama.fi'

# Thresholds (Gwei for gas, USD for TVL)
DEFAULT_THRESHOLD_GAS = 50.0
DEFAULT_THRESHOLD_TVL = 1000000.0

# Request Configuration
DEFAULT_THREAD_COUNT = 4
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
RETRY_DELAY = 1

# Logging
LOG_FILE = 'zen-scope-utils.log'
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
```

## Usage

### Basic Command-Line Usage

```bash
# Display current gas prices for all networks
zen-scope-utils --gas-prices

# Monitor gas prices with custom threshold (100 Gwei)
zen-scope-utils --gas-prices --gas-threshold 100

# Check TVL across protocols
zen-scope-utils --tvl

# Analyze token prices
zen-scope-utils --tokens CELO,MATIC,ETH

# Export results to JSON
zen-scope-utils --gas-prices --output results.json

# Full analytics report
zen-scope-utils --full-report --threads 8

# Display help
zen-scope-utils --help
```

### Programmatic Usage

```python
from main import GasPriceMonitor, TokenAnalyzer, TVLTracker

monitor = GasPriceMonitor()
gas_data = monitor.fetch_gas_prices(['polygon', 'celo'])
print(gas_data)

analyzer = TokenAnalyzer()
token_prices = analyzer.get_token_prices(['MATIC', 'CELO'])
print(token_prices)

tracker = TVLTracker()
tvl_data = tracker.get_protocol_tvl()
print(tvl_data)
```

## Example Output

```json
{
  "timestamp": "2025-01-15T10:30:45Z",
  "gas_prices": {
    "polygon": {
      "standard": 45.2,
      "fast": 67.8,
      "instant": 89.5,
      "unit": "Gwei"
    },
    "celo": {
      "standard": 12.3,
      "fast": 18.5,
      "instant": 25.1,
      "unit": "Gwei"
    }
  },
  "tokens": {
    "MATIC": {"usd": 0.98, "change_24h": 2.34},
    "CELO": {"usd": 1.45, "change_24h": -1.2}
  },
  "tvl": {
    "aave": 10500000000.0,
    "uniswap": 8300000000.0
  },
  "alerts": [
    {"type": "GAS_THRESHOLD", "network": "polygon", "value": 89.5, "threshold": 80.0}
  ]
}
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `--gas-prices` | Fetch current gas prices for all networks |
| `--gas-threshold GWEI` | Set gas price alert threshold (default: 50) |
| `--tokens TOKEN1,TOKEN2` | Get prices for specific tokens |
| `--tvl` | Show protocol TVL data |
| `--tvl-threshold USD` | Set TVL alert threshold (default: 1M) |
| `--full-report` | Generate comprehensive analytics report |
| `--output FILE` | Export results to JSON file |
| `--threads N` | Number of concurrent request threads (default: 4) |
| `--debug` | Enable debug logging |
| `--help` | Display help message |

## FAQ

**Q: What networks does zen-Scope-utils support?**
A: Currently supports Celo, Polygon, and zkSync. Additional networks can be added via configuration.

**Q: How often should I run the utility?**
A: Gas prices update every block (seconds). Recommended frequency depends on your use case: every 30 seconds for active trading, every 5 minutes for monitoring.

**Q: Can I use this in production?**
A: Yes, zen-Scope-utils is production-ready. Use Docker for containerized deployment and implement proper error handling.

**Q: What are the API rate limits?**
A: CoinGecko has generous free-tier limits (10-50 calls/minute). DefiLlama typically has no strict limits. Implement your own rate limiting if needed.

**Q: How do I customize thresholds?**
A: Edit `config.py` or pass threshold values via CLI flags (`--gas-threshold`, `--tvl-threshold`).

**Q: Does it support webhooks or alerts?**
A: Currently logs to file and console. Extend the codebase to add Slack, Discord, or email integrations.

**Q: Can I monitor historical data?**
A: Current version focuses on real-time data. Historical analysis can be implemented by logging results over time.

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please ensure code follows PEP 8 and includes appropriate logging.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

For issues, feature requests, or questions, please open an issue on GitHub.

---

**Made with ❤️ by zen-Scope-utils contributors**