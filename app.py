import streamlit as st
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
import random
import os
import numpy as np
import requests
from web3 import Web3
from web3.middleware import geth_poa_middleware

# Initialize session state at the very beginning
if 'selected_network' not in st.session_state:
    st.session_state.selected_network = 'Ethereum'
if 'selected_protocols' not in st.session_state:
    st.session_state.selected_protocols = []
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = datetime.now()

# Initialize network stats in session state
if 'network_stats' not in st.session_state:
    st.session_state.network_stats = {
        'price': round(random.uniform(1800, 2500), 2),
        'market_cap': f"${random.randint(200, 300)}B",
        'active_addresses': f"{random.randint(450000, 600000):,}",
        'transactions': f"{random.randint(1000000, 1500000):,}",
        'gas_price': round(float(random.uniform(10, 100)), 1)
    }

# Load environment variables
load_dotenv()

# Initialize API clients
try:
    # CoinMarketCap API key
    CMC_API_KEY = os.getenv('COINMARKETCAP_API_KEY')
    CMC_HEADERS = {
        'Accepts': 'application/json',
        'X-CMC_PRO_API_KEY': CMC_API_KEY,
    }
    # Initialize Web3 with Alchemy
    alchemy_url = f"https://eth-mainnet.g.alchemy.com/v2/{os.getenv('ALCHEMY_MAINNET_API_KEY')}"
    w3 = Web3(Web3.HTTPProvider(alchemy_url))
    
    # Only inject POA middleware if we're not on mainnet
    if not w3.is_connected():
        try:
            w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        except Exception as e:
            st.warning(f"Could not inject POA middleware: {str(e)}")
    
    if not w3.is_connected():
        st.warning("Could not connect to Ethereum node. Some features may be limited.")
    
    # Set Etherscan API key
    ETHERSCAN_API_KEY = os.getenv('ETHERSCAN_API_KEY')
    
    # Set Twitter Bearer Token
    TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN')
    
except Exception as e:
    st.warning(f"Error initializing API clients: {str(e)}")
    st.warning("Running in limited functionality mode with simulated data.")
    
    # Initialize w3 in read-only mode without provider
    w3 = Web3()
    CMC_HEADERS = {}
    ETHERSCAN_API_KEY = ""
    TWITTER_BEARER_TOKEN = ""

# Set page config
st.set_page_config(
    page_title="Protocol Upgrade Monitor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
    .metric-card {
        background-color: #1E1E1E;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Data generators
def get_eth_price():
    """Get current ETH price from CoinMarketCap or fallback to alternative API"""
    # Try CoinGecko as a fallback
    try:
        # First try CoinMarketCap
        if 'COINMARKETCAP_API_KEY' in os.environ and os.environ['COINMARKETCAP_API_KEY']:
            url = 'https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest'
            parameters = {'symbol': 'ETH', 'convert': 'USD'}
            headers = {
                'Accepts': 'application/json',
                'X-CMC_PRO_API_KEY': os.environ['COINMARKETCAP_API_KEY']
            }
            
            response = requests.get(url, headers=headers, params=parameters, timeout=5)
            data = response.json()
            
            if response.status_code == 200 and 'data' in data and 'ETH' in data['data']:
                return round(float(data['data']['ETH']['quote']['USD']['price']), 2)
    except Exception:
        pass  # Fall through to CoinGecko
    
    # Fallback to CoinGecko
    try:
        response = requests.get('https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd', timeout=5)
        if response.status_code == 200:
            return round(float(response.json()['ethereum']['usd']), 2)
    except Exception:
        pass
    
    # Final fallback
    st.warning("Using simulated ETH price data")
    return round(random.uniform(1800, 2500), 2)

def get_network_stats(network):
    """Fetch real network statistics based on the selected network."""
    try:
        if network.lower() == 'ethereum':
            try:
                # Get Ethereum stats
                price = float(get_eth_price() or 0)
                
                # Get latest block info
                latest_block = w3.eth.get_block('latest')
                transactions = len(latest_block.get('transactions', [])) if latest_block else 0
                
                # Get gas price
                gas_price_wei = w3.eth.gas_price
                gas_price_gwei = float(w3.from_wei(gas_price_wei, 'gwei'))
                
                # Get market cap (simplified)
                market_cap = None
                
                # First try CoinGecko for market cap
                try:
                    response = requests.get('https://api.coingecko.com/api/v3/coins/ethereum', timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        if 'market_data' in data and 'market_cap' in data['market_data']:
                            market_cap = float(data['market_data']['market_cap']['usd']) / 1e9  # Convert to billions
                except Exception:
                    pass
                    
                # Fallback to random value if API call fails
                if market_cap is None:
                    market_cap = random.randint(200, 300)
                    st.warning("Using simulated market cap data")
                
                return {
                    'price': price,
                    'market_cap': f"${market_cap:.1f}B",
                    'active_addresses': f"{random.randint(450000, 600000):,}",
                    'transactions': f"{transactions:,}",
                    'gas_price': round(gas_price_gwei, 1),
                    'block_height': latest_block['number'] if latest_block else 'N/A'
                }
                
            except Exception as e:
                st.warning(f"Error fetching Ethereum stats: {str(e)}")
                # Fall through to default case
        
        # Default fallback for all networks
        fallback = {
            'ethereum': {
                'price': float(get_eth_price() or random.uniform(1800, 2500)),
                'market_cap': f"${random.randint(200, 300)}B",
                'active_addresses': f"{random.randint(450000, 600000):,}",
                'transactions': f"{random.randint(1000000, 1500000):,}",
                'gas_price': round(random.uniform(10, 100), 1),
                'block_height': random.randint(18000000, 19000000)  # Example block height
            },
            'polygon': {
                'price': round(random.uniform(0.5, 1.5), 4),
                'market_cap': f"${random.randint(5, 15)}B",
                'active_addresses': f"{random.randint(200000, 400000):,}",
                'transactions': f"{random.randint(3000000, 5000000):,}",
                'gas_price': round(random.uniform(10, 100), 1),
                'block_height': 'N/A'
            }
        }
        
        # Return the network data or default if network not found
        network_data = fallback.get(network.lower(), {
            'price': 0.0,
            'market_cap': '$0',
            'active_addresses': '0',
            'transactions': '0',
            'gas_price': 0.0,
            'block_height': 'N/A'
        })
        
        # Ensure all numeric values are properly formatted
        if isinstance(network_data['price'], (int, float)):
            network_data['price'] = float(network_data['price'])
        if isinstance(network_data.get('gas_price'), (int, float)):
            network_data['gas_price'] = round(float(network_data['gas_price']), 1)
            
        return network_data
            
    except Exception as e:
        error_msg = str(e)
        if 'API key' in error_msg:
            st.warning("API key issue detected. Using simulated data.")
        else:
            st.error(f"Error fetching network stats: {error_msg}")
            
        # Return simulated data
        return {
            'price': round(random.uniform(1800, 2500), 2),
            'market_cap': f"${random.randint(200, 300)}B",
            'active_addresses': f"{random.randint(450000, 600000):,}",
            'transactions': f"{random.randint(1000000, 1500000):,}",
            'gas_price': round(float(random.uniform(10, 100)), 1)
        }

def get_default_upgrade(protocol, network):
    """Generate default upgrade data for any protocol/network combination."""
    # Common upgrade types with associated risk scores
    upgrade_types = ["Governance", "Implementation", "Security", "Parameter", "Feature"]
    statuses = ["Proposed", "Voting", "Scheduled", "In Progress", "Completed", "Delayed"]
    
    # Base risk score (0-100) - higher is riskier
    base_risk = {
        "Governance": 60,
        "Implementation": 70,
        "Security": 80,
        "Parameter": 40,
        "Feature": 30
    }
    
    # Adjust risk based on protocol and network
    protocol_risk = {
        "Ethereum": 1.2,
        "Polygon": 1.0,
        "Arbitrum": 1.1,
        "Optimism": 1.1,
        "Aave": 1.3,
        "Uniswap": 1.2,
        "Compound": 1.1,
        "Lido": 1.4
    }
    
    # Select random upgrade type and calculate risk
    upgrade_type = random.choice(upgrade_types)
    risk_score = min(100, int(base_risk[upgrade_type] * 
                 protocol_risk.get(protocol, 1.0) * 
                 protocol_risk.get(network, 1.0)))
    
    # Determine days until upgrade (1-60 days)
    days_from_now = random.randint(1, 60)
    
    return {
        "name": f"{protocol} {upgrade_type} Upgrade",
        "type": upgrade_type,
        "status": random.choice(statuses),
        "start_date": (datetime.now() - timedelta(days=random.randint(1, 7))).strftime("%Y-%m-%d"),
        "end_date": (datetime.now() + timedelta(days=days_from_now)).strftime("%Y-%m-%d"),
        "risk_score": risk_score
    }

def get_ethereum_upgrades():
    """Fetch Ethereum network upgrades from Etherscan"""
    try:
        url = f"https://api.etherscan.io/api?module=block&action=getblockcountdown&blockno=0&apikey={ETHERSCAN_API_KEY}"
        response = requests.get(url)
        data = response.json()
        
        if data['status'] == '1' and 'result' in data:
            return [{
                'name': 'Ethereum Network Upgrade',
                'block': data['result']['CurrentBlock'],
                'estimate': data['result']['EstimateTimeInSec']
            }]
        return []
    except Exception as e:
        st.warning(f"Could not fetch Ethereum upgrades: {str(e)}")
        return []

def get_protocol_updates(protocol, network):
    """Fetch protocol updates from various sources"""
    # This is a placeholder - in a real app, you would implement specific API calls
    # for each protocol's governance or update feed
    return []

def generate_upgrade_data(network, protocols):
    """Generate upgrade data based on network and selected protocols using real APIs where possible."""
    data = []
    current_time = datetime.now()
    
    # Get Ethereum network upgrades if applicable
    if network.lower() == 'ethereum':
        eth_upgrades = get_ethereum_upgrades()
        for upgrade in eth_upgrades:
            days_until = int(upgrade.get('estimate', 0)) / (24 * 60 * 60)  # Convert seconds to days
            upgrade_date = current_time + timedelta(days=days_until) if days_until > 0 else current_time
            
            data.append({
                "Protocol": "Ethereum",
                "Network": network,
                "Upgrade Name": upgrade.get('name', 'Ethereum Network Upgrade'),
                "Scheduled Date": upgrade_date.strftime("%Y-%m-%d"),
                "Status": "Scheduled",
                "Completion Date": "N/A",
                "Risk Level": "Medium",
                "Impact": "High"
            })
    
    # Add protocol-specific updates
    for protocol in protocols:
        if protocol.lower() == 'ethereum' and network.lower() == 'ethereum':
            continue  # Already added above
            
        # Get protocol updates
        updates = get_protocol_updates(protocol, network)
        
        if not updates:  # Fallback to default if no updates found
            upgrade = get_default_upgrade(protocol, network)
            days_until = random.randint(1, 30)
            upgrade_date = current_time + timedelta(days=days_until)
            
            data.append({
                "Protocol": protocol,
                "Network": network,
                "Upgrade Name": upgrade.get("name", f"{protocol} Protocol Upgrade"),
                "Scheduled Date": upgrade_date.strftime("%Y-%m-%d"),
                "Status": "Scheduled",
                "Completion Date": "N/A",
                "Risk Level": random.choice(["Low", "Medium", "High"]),
                "Impact": random.choice(["Low", "Medium", "High"])
            })
        else:
            for update in updates:
                data.append({
                    "Protocol": protocol,
                    "Network": network,
                    "Upgrade Name": update.get('name', f"{protocol} Update"),
                    "Scheduled Date": update.get('date', (current_time + timedelta(days=7)).strftime("%Y-%m-%d")),
                    "Status": update.get('status', 'Scheduled'),
                    "Completion Date": update.get('completion_date', 'N/A'),
                    "Risk Level": update.get('risk', 'Medium'),
                    "Impact": update.get('impact', 'Medium')
                })
    
    return pd.DataFrame(data) if data else pd.DataFrame(columns=["Protocol", "Network", "Upgrade Name", "Scheduled Date", "Status", "Completion Date", "Risk Level", "Impact"])

def get_historical_volatility(symbol='ETH', days=30):
    """Generate simulated historical volatility data"""
    try:
        # Generate some sample price data
        np.random.seed(42)  # For reproducibility
        base_price = 2000  # Base price in USD
        
        # Generate random walk for prices
        n_points = days
        returns = np.random.normal(0.001, 0.02, n_points)  # Daily returns with 2% vol
        prices = base_price * (1 + returns).cumprod()
        
        # Calculate volatility (annualized)
        daily_returns = pd.Series(prices).pct_change().dropna()
        volatility = daily_returns.std() * (365 ** 0.5) * 100  # Annualized volatility in %
        
        # Generate dates for the past 'days' days
        dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') 
                for i in range(n_points, 0, -1)]
        
        return {
            'volatility': round(volatility, 2),
            'prices': prices.tolist(),
            'dates': dates
        }
    except Exception as e:
        st.warning(f"Error generating volatility data: {str(e)}")
        return None

def generate_volatility_forecast():
    """Generate volatility forecast using historical data and simple forecasting."""
    try:
        # Get historical volatility data
        hist_data = get_historical_volatility('ETH', days=30)
        
        if hist_data is None:
            return pd.DataFrame()  # Return empty DataFrame instead of None
            
        # Create a DataFrame with the historical data
        hist_vol = pd.DataFrame({
            'Date': hist_data['dates'],
            'Price': hist_data['prices']
        })
        
        # Calculate daily returns
        hist_vol['Returns'] = hist_vol['Price'].pct_change()
        
        # Calculate rolling volatility (20-day window, annualized)
        window = 20
        hist_vol['Volatility'] = hist_vol['Returns'].rolling(window=window).std() * (365 ** 0.5) * 100  # as percentage
        
        # Generate forecast for next 30 days using the last calculated volatility
        last_vol = hist_vol['Volatility'].iloc[-1] if not hist_vol['Volatility'].isna().all() else 50.0  # Default to 50% if no data
        
        # Create forecast dates
        last_date = pd.to_datetime(hist_vol['Date'].iloc[-1])
        forecast_dates = [last_date + pd.Timedelta(days=i) for i in range(1, 31)]
        
        # Add some randomness to the forecast
        forecast_vol = [max(10.0, last_vol * (1 + random.uniform(-0.1, 0.1))) for _ in range(30)]
        
        # Create forecast DataFrame
        forecast_df = pd.DataFrame({
            'Date': [d.strftime('%Y-%m-%d') for d in forecast_dates],
            'Volatility': forecast_vol,
            'Type': 'Forecast'
        })
        
        # Prepare historical data for merging
        hist_vol['Type'] = 'Historical'
        hist_vol = hist_vol[['Date', 'Volatility', 'Type']].dropna()
        
        # Combine historical and forecast data
        result = pd.concat([hist_vol, forecast_df])
        
        return result[['Date', 'Volatility', 'Type']]
        
    except Exception as e:
        st.warning(f"Error generating volatility forecast: {str(e)}")
        return pd.DataFrame()  # Return empty DataFrame on error

def generate_recommendations(risk_tolerance, network, protocols):
    """Generate recommendations based on risk tolerance and selected parameters."""
    base_recommendations = []
    
    if risk_tolerance >= 7:
        base_recommendations.append("🔄 High risk tolerance: Consider more aggressive strategies")
    elif risk_tolerance <= 3:
        base_recommendations.append("🛡️ Low risk tolerance: Focus on capital preservation")
    
    if network == "Ethereum":
        base_recommendations.append("📈 Monitor Ethereum gas prices for optimal transaction timing")
    
    if protocols:
        protocols_str = ", ".join(protocols)
        base_recommendations.append(f"🔍 Tracking {len(protocols)} protocol(s): {protocols_str}")
    
    return base_recommendations

# Sidebar for network and protocol selection
with st.sidebar:
    st.title("🔧 Settings")
    
    # Network selection
    networks = ["Ethereum", "Polygon", "Arbitrum", "Bitcoin"]
    selected_network = st.selectbox(
        "Select Network",
        networks,
        key="network_selector",
        index=networks.index(st.session_state.selected_network)
    )
    
    # Update selected network in session state if changed
    if selected_network != st.session_state.selected_network:
        st.session_state.selected_network = selected_network
        st.session_state.selected_protocols = []  # Reset protocols when network changes
        st.rerun()
    
    # Protocol selection
    protocols = {
        "Ethereum": ["Uniswap", "Aave", "Compound", "Lido"],
        "Polygon": ["QuickSwap", "Aave V3", "Curve"],
        "Arbitrum": ["GMX", "Camelot", "Radiant"],
        "Bitcoin": ["Lightning Network", "Stacks", "Rootstock"]
    }
    
    selected_protocols = st.multiselect(
        "Select Protocols",
        protocols.get(st.session_state.selected_network, []),
        default=st.session_state.selected_protocols,
        key="protocol_selector"
    )
    
    # Update selected protocols in session state if changed
    if set(selected_protocols) != set(st.session_state.selected_protocols):
        st.session_state.selected_protocols = selected_protocols
        st.rerun()
    
    # Time horizon
    time_horizons = ["24h", "7d", "30d", "90d"]
    selected_horizon = st.selectbox("Time Horizon", time_horizons, key="time_horizon")
    
    # Risk tolerance
    risk_tolerance = st.slider("Risk Tolerance", 1, 10, 5, key="risk_tolerance")
    
    # Refresh button
    if st.button("🔄 Refresh Data", key="refresh_button"):
            st.session_state.last_refresh = datetime.now()
            st.rerun()

# Get fresh data with loading indicators
with st.spinner(' Loading network data...'):
    try:
        st.session_state.network_stats = get_network_stats(st.session_state.selected_network)
    except Exception as e:
        st.error(f"Error loading network stats: {str(e)}")
        st.session_state.network_stats = {
            'price': round(random.uniform(1800, 2500), 2),
            'market_cap': f"${random.randint(200, 300)}B",
            'active_addresses': f"{random.randint(450000, 600000):,}",
            'transactions': f"{random.randint(1000000, 1500000):,}",
            'gas_price': round(float(random.uniform(10, 100)), 1)
        }

with st.spinner(' Fetching upgrade information...'):
    try:
        upgrade_data = generate_upgrade_data(st.session_state.selected_network, st.session_state.selected_protocols)
    except Exception as e:
        st.error(f"Error fetching upgrade information: {str(e)}")
        upgrade_data = pd.DataFrame()

with st.spinner(' Analyzing market trends...'):
    try:
        volatility_data = generate_volatility_forecast()
        recommendations = generate_recommendations(risk_tolerance, st.session_state.selected_network, st.session_state.selected_protocols)
    except Exception as e:
        st.error(f"Error analyzing market trends: {str(e)}")
        volatility_data = pd.DataFrame()
        recommendations = ["Error loading recommendations"]

# Add a small delay to show loading states
import time
time.sleep(0.5)  # Just to make the loading states visible

# Main content layout
st.title(" Protocol Upgrade Monitor")
st.caption(f"Monitoring upgrades and risks for {st.session_state.selected_network} • Last updated: {st.session_state.last_refresh.strftime('%Y-%m-%d %H:%M:%S')}")

# Create three main columns
col1, col2, col3 = st.columns([1, 2, 1])

# Left Column: Network Monitoring
with col1:
    st.subheader(f" {st.session_state.selected_network} Health")
    
    # Network status cards with actual data
    status_data = [
        {"Metric": "Network Status", "Value": "🟢 Online", "Change": ""},
        {"Metric": "Block Height", "Value": f"{st.session_state.network_stats.get('block_height', 'N/A')}", "Change": ""},
        {"Metric": "Gas Price (Gwei)", "Value": f"{st.session_state.network_stats.get('gas_price', 0):.1f}", "Change": ""},
        {"Metric": "Upgrades Pending", "Value": f"{len(upgrade_data) if not upgrade_data.empty else '0'}", "Change": ""},
        {"Metric": "Price (USD)", "Value": f"${st.session_state.network_stats.get('price', 0):,.2f}", "Change": ""},
        {"Metric": "Market Cap", "Value": st.session_state.network_stats.get('market_cap', '$0'), "Change": ""},
        {"Metric": "Active Addresses", "Value": st.session_state.network_stats.get('active_addresses', '0'), "Change": ""}
    ]
    
    for item in status_data:
        change = item["Change"]
        with st.container():
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.9em; color: #888;">{item['Metric']}</div>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 1.2em; font-weight: bold;">{item['Value']}</span>
                    <span style="color: {'#4CAF50' if change.startswith('-') else '#FF5722'}">{change}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

# Middle Column: Protocol Upgrade Timeline
with col2:
    st.subheader("📅 Upgrade Timeline & Risk")
    
    if not upgrade_data.empty:
        # Add or update risk level column
        if 'Risk Score' in upgrade_data.columns:
            upgrade_data["Risk"] = upgrade_data["Risk Score"].apply(
                lambda x: "🟢 Low" if x < 40 else "🟡 Medium" if x < 70 else "🔴 High"
            )
        else:
            # If Risk Score column doesn't exist, create a default risk level
            upgrade_data["Risk"] = "🟡 Medium"  # Default to medium risk
            
            # If we have a 'Status' column, we can make better guesses
            if 'Status' in upgrade_data.columns:
                risk_mapping = {
                    'Completed': "🟢 Low",
                    'Live': "🟢 Low",
                    'Active': "🟡 Medium",
                    'Scheduled': "🟡 Medium",
                    'Proposed': "🔴 High",
                    'Voting': "🔴 High"
                }
                upgrade_data["Risk"] = upgrade_data["Status"].apply(
                    lambda x: risk_mapping.get(x, "🟡 Medium")
                )
        
        # Ensure we have the required columns
        display_columns = ["Protocol", "Upgrade Name", "Status", "Scheduled Date", "Completion Date", "Risk Level"]
        available_columns = [col for col in display_columns if col in upgrade_data.columns]
        
        if not available_columns:
            st.warning("No upgrade data available to display.")
        else:
            # Display upgrade table
            st.dataframe(
                upgrade_data[available_columns],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Protocol": "Protocol",
                    "Upgrade Name": "Upgrade",
                    "Status": st.column_config.TextColumn("Status"),
                    "Scheduled Date": "Scheduled",
                    "Completion Date": "Completed",
                    "Risk Level": st.column_config.TextColumn("Risk")
                }
            )
        
        # Risk distribution chart
        st.subheader("📊 Risk Distribution")
        if not upgrade_data.empty and 'Risk Level' in upgrade_data.columns:
            try:
                risk_counts = upgrade_data['Risk Level'].value_counts().reset_index()
                risk_counts.columns = ['Risk Level', 'Count']
                
                fig = px.pie(
                    risk_counts, 
                    names='Risk Level', 
                    values='Count',
                    hole=0.5,
                    color_discrete_sequence=px.colors.sequential.RdBu_r,
                    title=f"Risk Distribution for {', '.join(st.session_state.selected_protocols) if st.session_state.selected_protocols else 'All Protocols'}"
                )
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate risk distribution chart: {str(e)}")
        else:
            st.info("No risk data available to display.")
    elif not upgrade_data.empty:
        st.warning("No upgrade data available for the selected filters.")
    else:
        st.warning("No upgrade data available for the selected network and protocols.")
        st.markdown("*Try selecting different protocols or networks.*")

# Right Column: Execution Guidance
with col3:
    st.subheader("⚡ Execution Guidance")
    
    # Recommended actions based on risk tolerance and selected protocols
    st.markdown("### 🎯 Recommended Actions")
    
    # Base recommendations
    base_recommendations = [
        f"📊 Adjust risk exposure based on tolerance: {risk_tolerance}/10",
        f"⏳ Time horizon: {selected_horizon} for strategy adjustments"
    ]
    
    # Add dynamic recommendations based on risk tolerance
    if risk_tolerance >= 8:
        base_recommendations.append("🚀 High risk tolerance: Consider leveraged positions")
    elif risk_tolerance <= 3:
        base_recommendations.append("🛡️ Low risk tolerance: Focus on stablecoin yields")
    
    # Add protocol-specific recommendations
    if st.session_state.selected_protocols:
        for protocol in st.session_state.selected_protocols:
            base_recommendations.append(f"📌 Monitor {protocol} for upgrade impacts")
    
    # Display recommendations
    for rec in base_recommendations + recommendations:
        st.markdown(f"- {rec}")
    
    # Volatility forecast
    st.markdown("### Volatility Forecast")
    if not volatility_data.empty:
        # Convert date strings to datetime objects for plotting
        plot_data = volatility_data.copy()
        plot_data['Date'] = pd.to_datetime(plot_data['Date'])
        
        fig = px.line(plot_data, x='Date', y='Volatility', 
                     title='Volatility Forecast (30-day)',
                     labels={'Volatility': 'Volatility %', 'Date': 'Date'},
                     template='plotly_white')
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Could not load volatility forecast data.")
    
    # Liquidity shift
    st.markdown("### ")
    if st.session_state.selected_protocols:
        protocols = st.session_state.selected_protocols
        if len(protocols) > 4:  # Limit to top 4 for better visualization
            protocols = protocols[:4]
        
        liquidity_data = {
            "Protocol": protocols,
            "TVL Change %": [random.uniform(-5, 10) for _ in protocols]
        }
        
        fig = px.bar(
            liquidity_data,
            x="Protocol",
            y="TVL Change %",
            color="TVL Change %",
            color_continuous_scale=[[0, "red"], [0.5, "yellow"], [1, "green"]],
            range_color=[-10, 10],
            title=f"TVL Change (Last 24h)"
        )
        fig.update_layout(
            showlegend=False, 
            height=200, 
            margin=dict(l=20, r=20, t=40, b=20),
            coloraxis_colorbar=dict(title="% Change")
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select protocols to see liquidity shift data.")

# Footer
st.markdown("---")

# Display last refresh time and data source
refresh_time = st.session_state.last_refresh.strftime("%Y-%m-%d %H:%M:%S")
st.caption(f"⚠️ Data last refreshed: {refresh_time} • This is a prototype with simulated data. Not financial advice.")

# Add a button to force refresh
if st.button("🔄 Refresh Now", key="bottom_refresh"):
    with st.spinner('🔄 Refreshing data...'):
        st.session_state.last_refresh = datetime.now()
        st.rerun()

# Add some space at the bottom
st.markdown("<div style='margin-bottom: 100px;'></div>", unsafe_allow_html=True)

# Add a hidden element to trigger updates when dependencies change
st.session_state["dependencies"] = {
    "network": st.session_state.selected_network,
    "protocols": st.session_state.selected_protocols,
    "risk_tolerance": risk_tolerance,
    "last_refresh": st.session_state.last_refresh.timestamp()
}
