# Protocol Upgrade Monitoring System

A comprehensive system for monitoring blockchain protocol upgrades, assessing risks, and providing execution guidance for crypto trading strategies.

## 🚀 Features

- 🎯 **Real-time monitoring** of protocol upgrades across multiple blockchains
- 📊 **Risk assessment** with multiple factors (technical, governance, market, liquidity)
- 📈 **Volatility forecasting** using GARCH/EGARCH models and market data
- 💧 **Liquidity analysis** with real-time market data
- 🏛️ **Governance proposal** tracking and risk scoring
- 🤖 **AI-powered recommendations** for portfolio management
- 🖥️ **Interactive dashboard** with real-time updates

## 🛠️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/protocol-upgrade-monitor.git
   cd protocol-upgrade-monitor
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## 🔑 API Configuration

You'll need the following API keys for full functionality:

1. **Etherscan API Key** - For Ethereum blockchain data
   - Get it from: [Etherscan](https://etherscan.io/apis)

2. **CoinMarketCap API Key** - For market data and prices
   - Get it from: [CoinMarketCap](https://pro.coinmarketcap.com/account)

3. **Alchemy API Key** - For Ethereum node access
   - Get it from: [Alchemy](https://dashboard.alchemy.com/)

4. **Twitter API Key** (Optional) - For social sentiment analysis
   - Get it from: [Twitter Developer Portal](https://developer.twitter.com/)

## ⚙️ Environment Setup

Edit the `.env` file with your API keys:

```env
# Blockchain Explorers
ETHERSCAN_API_KEY=your_etherscan_api_key

# Market Data
COINMARKETCAP_API_KEY=your_coinmarketcap_api_key

# Web3 Providers
ALCHEMY_MAINNET_API_KEY=your_alchemy_mainnet_api_key

# Social Media (Optional)
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
```

## 🚀 Running the Application

1. Start the Streamlit dashboard:
   ```bash
   streamlit run app.py
   ```

2. Open your browser and navigate to:
   ```
   http://localhost:8501
   ```

## 📊 Data Sources

- **Blockchain Data**: Ethereum, Polygon, Arbitrum, Optimism
- **Market Data**: CoinMarketCap API
- **On-chain Data**: Web3.py via Alchemy
- **Social Data**: Twitter API (optional)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
COINGECKO_API_KEY=your_coingecko_api_key

# Social Media
TWITTER_BEARER_TOKEN=your_twitter_bearer_token

# Web3 Providers
INFURA_PROJECT_ID=your_infura_project_id
ALCHEMY_API_KEY=your_alchemy_api_key
```

## Usage

### Running the Dashboard

```bash
streamlit run app.py
```

### Command Line Interface

```bash
# Get help
python -m cli --help

# Monitor a specific protocol
python -m cli monitor --protocol aave --network ethereum

# Run risk assessment
python -m cli assess --protocol uniswap
```

## Project Structure

```
protocol-upgrade-monitor/
├── app.py                 # Main Streamlit application
├── config.py              # Configuration settings
├── data_collector.py      # Data collection from various APIs
├── risk_assessment.py     # Risk scoring and analysis
├── models/                # ML models for prediction
│   ├── volatility.py
│   ├── liquidity.py
│   └── sentiment.py
├── utils/                 # Utility functions
│   ├── blockchain.py
│   ├── api_client.py
│   └── cache.py
├── tests/                 # Unit and integration tests
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## API Documentation

### Data Collection API

#### `get_protocol_events(protocol: str, network: str = "ethereum") -> List[Dict]`

Get recent events for a protocol.

**Parameters:**
- `protocol`: Protocol name (e.g., 'aave', 'uniswap')
- `network`: Blockchain network (default: 'ethereum')

**Returns:**
List of protocol events with timestamps and details

#### `get_risk_score(protocol: str, network: str = "ethereum") -> Dict`

Calculate risk score for a protocol.

**Parameters:**
- `protocol`: Protocol name
- `network`: Blockchain network

**Returns:**
Dictionary with risk score and breakdown by category

## Risk Model

The risk assessment is based on four main components:

1. **Technical Risk (30%)**
   - Smart contract complexity
   - Audit status
   - Bug bounty program
   - Historical incidents

2. **Governance Risk (25%)**
   - Proposal activity
   - Voter participation
   - Voting power concentration
   - Proposal success rate

3. **Market Risk (25%)**
   - Price volatility
   - Trading volume
   - Market cap
   - Correlation with BTC/ETH

4. **Liquidity Risk (20%)**
   - TVL (Total Value Locked)
   - Liquidity depth
   - Slippage
   - Concentration risk

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This software is for educational and informational purposes only. It does not constitute financial advice. Cryptocurrency trading involves substantial risk of loss and is not suitable for every investor.
