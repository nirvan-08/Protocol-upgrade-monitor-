"""
Data collection module for Protocol Upgrade Monitoring System.
Handles data retrieval from various blockchain and market data sources.
"""
import json
import time
import logging
from typing import Dict, List, Optional, Union, Any
import requests
from web3 import Web3
from web3.middleware import geth_poa_middleware
import pandas as pd
from datetime import datetime, timedelta

from config import (
    ETHERSCAN_API_KEY, COINGECKO_API_KEY, ETHERSCAN_API_URL, 
    COINGECKO_API_URL, DEFI_LLAMA_API_URL, NETWORKS, PROTOCOLS
)
import random
from datetime import datetime, timedelta

# Set up logging
logger = logging.getLogger(__name__)

class DataCollector:
    """Handles data collection from various blockchain and market data sources."""
    
    def __init__(self, network: str = "ethereum"):
        """Initialize the data collector with network configuration.
        
        Args:
            network: The blockchain network to connect to (e.g., 'ethereum', 'polygon')
        """
        self.network = network.lower()
        if self.network not in NETWORKS:
            raise ValueError(f"Unsupported network: {network}")
            
        self.network_config = NETWORKS[self.network]
        self.w3 = self._init_web3()
        self.session = requests.Session()
        
    def _init_web3(self) -> Web3:
        """Initialize Web3 connection."""
        w3 = Web3(Web3.HTTPProvider(self.network_config["rpc_url"]))
        
        # Inject POA middleware for networks like Polygon that use Proof of Authority
        if self.network in ["polygon", "arbitrum"]:
            w3.middleware_onion.inject(geth_poa_middleware, layer=0)
            
        if not w3.is_connected():
            logger.warning(f"Failed to connect to {self.network} node")
            
        return w3
    
    def get_block_number(self) -> int:
        """Get the latest block number."""
        try:
            return self.w3.eth.block_number
        except Exception as e:
            logger.error(f"Error getting block number: {e}")
            return 0
    
    def get_contract_events(
        self, 
        contract_address: str, 
        event_name: str, 
        from_block: int = 0, 
        to_block: Union[str, int] = "latest",
        abi: Optional[list] = None
    ) -> List[Dict]:
        """Get events from a smart contract.
        
        Args:
            contract_address: The address of the smart contract
            event_name: Name of the event to filter
            from_block: Starting block number
            to_block: Ending block number or 'latest'
            abi: Optional ABI for the contract
            
        Returns:
            List of event logs
        """
        return []  # Placeholder implementation
    
    def get_token_price(self, token_id: str, vs_currency: str = "usd") -> float:
        url = f"https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"
        headers = {
            "X-CMC_PRO_API_KEY": os.getenv("COINMARKETCAP_API_KEY"),
            "Accepts": "application/json"
        }
        params = {
            "symbol": token_id.upper(),
            "convert": vs_currency.upper()
        }
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        return float(data["data"][token_id.upper()]["quote"][vs_currency.upper()]["price"])

    
    def get_historical_price(
        self, 
        token_id: str, 
        vs_currency: str = "usd", 
        days: int = 30
    ) -> pd.DataFrame:
        """Get historical price data for a token."""
        try:
            historical_prices = MockDataGenerator.generate_historical_prices(days)
            df = pd.DataFrame(historical_prices, columns=["timestamp", "price"])
            df["date"] = pd.to_datetime(df["timestamp"], unit="ms")
            df = df.set_index("date")
            return df
            
        except Exception as e:
            logger.error(f"Error generating historical price: {e}")
            return pd.DataFrame()
    
    def get_protocol_tvl(self, protocol: str) -> Dict[str, float]:
        """Get TVL (Total Value Locked) for a protocol."""
        try:
            return MockDataGenerator.generate_protocol_tvl(protocol, self.network)
        except Exception as e:
            logger.error(f"Error generating protocol TVL: {e}")
            return {
                "current": 0,
                "tvl_24h_ago": 0,
                "change_24h": 0
            }
    
    def get_governance_proposals(self, protocol: str) -> List[Dict]:
        """Get governance proposals for a protocol."""
        try:
            return MockDataGenerator.generate_governance_proposals(protocol)
        except Exception as e:
            logger.error(f"Error generating governance proposals: {e}")
            return []
    
    def _get_aave_governance_proposals(self) -> List[Dict]:
        """Get Aave governance proposals."""
        # This is a simplified example - in practice, you would query the Aave governance contract
        return [
            {
                "id": "AIP-42",
                "title": "Update Risk Parameters",
                "status": "Active",
                "start_date": "2023-11-10T00:00:00Z",
                "end_date": "2023-11-17T00:00:00Z",
                "for_votes": 1500000,
                "against_votes": 250000,
                "abstain_votes": 100000,
                "quorum_reached": True,
                "executed": False,
                "url": "https://app.aave.com/governance/proposal/42"
            },
            # Add more mock proposals as needed
        ]
    
    def _get_uniswap_governance_proposals(self) -> List[Dict]:
        """Get Uniswap governance proposals."""
        # This is a simplified example - in practice, you would query the Uniswap governance contract
        return [
            {
                "id": "UP-15",
                "title": "Fee Switch Activation",
                "status": "Pending",
                "start_date": "2023-11-15T00:00:00Z",
                "end_date": "2023-11-22T00:00:00Z",
                "for_votes": 0,
                "against_votes": 0,
                "abstain_votes": 0,
                "quorum_reached": False,
                "executed": False,
                "url": "https://app.uniswap.org/#/vote/15"
            },
            # Add more mock proposals as needed
        ]
    
    def get_social_sentiment(self, query: str, days: int = 7) -> Dict[str, float]:
        """Get social media sentiment for a query."""
        # In a real implementation, this would query Twitter/Reddit API
        # This is a mock implementation
        return {
            "positive": 0.65,
            "negative": 0.15,
            "neutral": 0.20,
            "volume": 1245,
            "sentiment_score": 0.75  # -1 to 1 scale
        }

class MockDataGenerator:
    """Mock data generator for testing and development."""
    
    @staticmethod
    def generate_token_price(token_id: str, vs_currency: str = "usd") -> float:
        """Generate mock token price."""
        # Base prices for common tokens
        base_prices = {
            'ethereum': 2000.0,
            'bitcoin': 40000.0,
            'aave': 100.0,
            'uniswap': 10.0,
        }
        return base_prices.get(token_id.lower(), random.uniform(1.0, 1000.0))
    
    @staticmethod
    def generate_historical_prices(days: int = 30) -> list:
        """Generate mock historical price data."""
        prices = []
        now = int(datetime.now().timestamp() * 1000)
        day_ms = 24 * 60 * 60 * 1000
        base_price = random.uniform(1000, 3000)
        
        for i in range(days):
            timestamp = now - (days - i) * day_ms
            price = base_price * (1 + random.uniform(-0.1, 0.1))
            prices.append((timestamp, price))
        
        return prices
    
    @staticmethod
    def generate_protocol_tvl(protocol: str, network: str) -> dict:
        """Generate mock TVL data for a protocol."""
        base_tvl = {
            'aave': 5_000_000_000,
            'uniswap': 3_000_000_000,
            'compound': 2_000_000_000,
        }.get(protocol.lower(), random.uniform(1_000_000, 10_000_000))
        
        change_24h = random.uniform(-0.1, 0.1)  # -10% to +10% change
        tvl_24h_ago = base_tvl / (1 + change_24h)
        
        return {
            'current': base_tvl,
            'tvl_24h_ago': tvl_24h_ago,
            'change_24h': change_24h * 100  # as percentage
        }
    
    @staticmethod
    def generate_governance_proposals(protocol: str) -> list:
        """Generate mock governance proposals."""
        proposals = {
            'aave': [
                {
                    'id': 'AIP-42',
                    'title': 'Update Risk Parameters',
                    'status': 'Active',
                    'start_date': (datetime.now() - timedelta(days=2)).isoformat(),
                    'end_date': (datetime.now() + timedelta(days=5)).isoformat(),
                    'for_votes': 1500000,
                    'against_votes': 250000,
                    'abstain_votes': 100000,
                    'quorum_reached': True,
                    'executed': False,
                    'url': f'https://app.aave.com/governance/proposal/42'
                }
            ],
            'uniswap': [
                {
                    'id': 'UP-15',
                    'title': 'Fee Switch Activation',
                    'status': 'Pending',
                    'start_date': (datetime.now() - timedelta(days=1)).isoformat(),
                    'end_date': (datetime.now() + timedelta(days=6)).isoformat(),
                    'for_votes': 0,
                    'against_votes': 0,
                    'abstain_votes': 0,
                    'quorum_reached': False,
                    'executed': False,
                    'url': 'https://app.uniswap.org/#/vote/15'
                }
            ]
        }
        
        return proposals.get(protocol.lower(), [])


# Example usage
if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    collector = DataCollector("ethereum")
    
    # Example: Get token price
    price = collector.get_token_price("ethereum")
    print(f"Current ETH price: ${price:,.2f}")
    
    # Example: Get historical prices
    hist_prices = collector.get_historical_price("ethereum", days=7)
    print("\nHistorical ETH prices (last 7 days):")
    print(hist_prices.head() if not hist_prices.empty else "No historical data available")
    
    # Example: Get protocol TVL
    tvl = collector.get_protocol_tvl("aave")
    print(f"\nAave TVL: ${tvl.get('current', 0):,.2f} (24h change: {tvl.get('change_24h', 0):.2f}%)")
    
    # Example: Get governance proposals
    proposals = collector.get_governance_proposals("aave")
    print("\nLatest AAVE governance proposals:")
    for p in proposals:
        print(f"- {p['id']}: {p['title']} ({p['status']})")
