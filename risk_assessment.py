"""
Risk assessment module for Protocol Upgrade Monitoring System.
Handles risk scoring, volatility forecasting, and liquidity analysis.
"""
import logging
from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
from arch import arch_model
from statsmodels.tsa.arima.model import ARIMA
from prophet import Prophet
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)

class RiskAssessor:
    """Handles risk assessment for protocol upgrades and market conditions."""
    
    def __init__(self):
        """Initialize the risk assessor with default models and parameters."""
        self.volatility_model = None
        self.liquidity_model = None
        self.sentiment_model = None
        self.scaler = StandardScaler()
        
    def calculate_risk_score(
        self,
        technical_risk: float,
        governance_risk: float,
        market_risk: float,
        liquidity_risk: float,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """Calculate an overall risk score based on multiple factors.
        
        Args:
            technical_risk: Technical risk score (0-100)
            governance_risk: Governance risk score (0-100)
            market_risk: Market risk score (0-100)
            liquidity_risk: Liquidity risk score (0-100)
            weights: Optional weights for each risk factor
            
        Returns:
            Dictionary containing overall risk score and individual components
        """
        if weights is None:
            weights = {
                'technical': 0.3,
                'governance': 0.25,
                'market': 0.25,
                'liquidity': 0.2
            }
            
        # Validate inputs
        for risk in [technical_risk, governance_risk, market_risk, liquidity_risk]:
            if not 0 <= risk <= 100:
                raise ValueError("Risk scores must be between 0 and 100")
                
        # Calculate weighted score
        total_weight = sum(weights.values())
        if not np.isclose(total_weight, 1.0):
            logger.warning(f"Weights sum to {total_weight}, normalizing to 1.0")
            total_weight = 1.0
            
        weighted_score = (
            technical_risk * weights['technical'] +
            governance_risk * weights['governance'] +
            market_risk * weights['market'] +
            liquidity_risk * weights['liquidity']
        ) / total_weight
        
        # Cap the score at 100
        overall_risk = min(weighted_score, 100)
        
        # Determine risk level
        if overall_risk >= 70:
            risk_level = "High"
        elif overall_risk >= 40:
            risk_level = "Medium"
        else:
            risk_level = "Low"
            
        return {
            'overall_risk': overall_risk,
            'risk_level': risk_level,
            'components': {
                'technical_risk': technical_risk,
                'governance_risk': governance_risk,
                'market_risk': market_risk,
                'liquidity_risk': liquidity_risk
            },
            'weights': weights
        }
    
    def forecast_volatility(
        self, 
        price_data: pd.Series, 
        model_type: str = 'GARCH', 
        forecast_horizon: int = 5
    ) -> Dict:
        """Forecast price volatility using GARCH or EGARCH models.
        
        Args:
            price_data: Historical price data (pandas Series with datetime index)
            model_type: Type of model to use ('GARCH' or 'EGARCH')
            forecast_horizon: Number of periods to forecast
            
        Returns:
            Dictionary containing forecast results and model information
        """
        if len(price_data) < 30:
            raise ValueError("At least 30 data points are required for volatility forecasting")
            
        # Calculate returns
        returns = 100 * price_data.pct_change().dropna()
        
        # Fit the model
        if model_type.upper() == 'GARCH':
            model = arch_model(returns, vol='Garch', p=1, q=1)
        elif model_type.upper() == 'EGARCH':
            model = arch_model(returns, vol='EGarch', p=1, q=1, o=1)
        else:
            raise ValueError("model_type must be either 'GARCH' or 'EGARCH'")
            
        # Fit the model
        model_fit = model.fit(disp='off')
        
        # Make forecasts
        forecast = model_fit.forecast(horizon=forecast_horizon)
        
        # Get forecasted volatility (annualized)
        forecast_vol = np.sqrt(forecast.variance.values[-1] * 365) * 100
        
        return {
            'forecast_volatility': forecast_vol.tolist(),
            'model_summary': str(model_fit.summary()),
            'model_params': model_fit.params.to_dict(),
            'last_volatility': np.sqrt(model_fit.conditional_volatility[-1] * 365) * 100,
            'model_type': model_type
        }
    
    def forecast_liquidity(
        self, 
        tvl_data: pd.Series, 
        model_type: str = 'Prophet',
        forecast_days: int = 7
    ) -> Dict:
        """Forecast TVL (Total Value Locked) changes using time series models.
        
        Args:
            tvl_data: Historical TVL data (pandas Series with datetime index)
            model_type: Type of model to use ('Prophet' or 'ARIMA')
            forecast_days: Number of days to forecast
            
        Returns:
            Dictionary containing forecast results and model information
        """
        if len(tvl_data) < 30:
            raise ValueError("At least 30 days of TVL data are required for forecasting")
            
        # Prepare data
        df = tvl_data.reset_index()
        df.columns = ['ds', 'y']
        
        if model_type == 'Prophet':
            # Fit Prophet model
            model = Prophet(
                yearly_seasonality=False,
                weekly_seasonality=True,
                daily_seasonality=False,
                changepoint_prior_scale=0.05
            )
            
            model.fit(df)
            
            # Create future dataframe
            future = model.make_future_dataframe(periods=forecast_days)
            
            # Make forecast
            forecast = model.predict(future)
            
            # Get forecast components
            forecast_values = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(forecast_days)
            
            # Calculate percentage change
            last_actual = df['y'].iloc[-1]
            forecast_pct_change = (forecast_values['yhat'].values / last_actual - 1) * 100
            
            return {
                'forecast_dates': forecast_values['ds'].dt.strftime('%Y-%m-%d').tolist(),
                'forecast_values': forecast_values['yhat'].values.tolist(),
                'lower_bound': forecast_values['yhat_lower'].values.tolist(),
                'upper_bound': forecast_values['yhat_upper'].values.tolist(),
                'pct_change': forecast_pct_change.tolist(),
                'model_type': 'Prophet',
                'model_components': model.component_modes
            }
            
        elif model_type == 'ARIMA':
            # Fit ARIMA model
            model = ARIMA(df['y'], order=(5,1,0))
            model_fit = model.fit()
            
            # Make forecast
            forecast = model_fit.forecast(steps=forecast_days)
            
            # Calculate percentage change
            last_actual = df['y'].iloc[-1]
            forecast_pct_change = (forecast / last_actual - 1) * 100
            
            return {
                'forecast_values': forecast.tolist(),
                'pct_change': forecast_pct_change.tolist(),
                'model_summary': str(model_fit.summary()),
                'model_type': 'ARIMA(5,1,0)'
            }
            
        else:
            raise ValueError("model_type must be either 'Prophet' or 'ARIMA'")
    
    def analyze_governance_risk(
        self, 
        proposal_data: List[Dict],
        protocol: str,
        historical_votes: Optional[List[Dict]] = None
    ) -> Dict:
        """Analyze governance risk based on proposal data and historical voting patterns.
        
        Args:
            proposal_data: List of governance proposals with voting data
            protocol: Protocol name (e.g., 'Aave', 'Uniswap')
            historical_votes: Optional historical voting data for trend analysis
            
        Returns:
            Dictionary containing governance risk metrics and analysis
        """
        if not proposal_data:
            return {
                'governance_risk': 0,
                'risk_factors': {},
                'active_proposals': 0
            }
            
        # Calculate basic metrics
        active_proposals = len([p for p in proposal_data if p.get('status') in ['Active', 'Pending']])
        total_votes = sum(p.get('for_votes', 0) + p.get('against_votes', 0) + p.get('abstain_votes', 0) 
                         for p in proposal_data)
        
        # Calculate voter participation rate (simplified)
        # In a real implementation, you'd compare to total token supply
        participation_rate = min(total_votes / 1_000_000, 1.0)  # Assuming 1M tokens as baseline
        
        # Calculate risk factors
        risk_factors = {
            'high_impact_changes': sum(1 for p in proposal_data 
                                     if 'upgrade' in p.get('title', '').lower() or 
                                     'parameter' in p.get('title', '').lower()),
            'high_controversy': sum(1 for p in proposal_data 
                                  if p.get('for_votes', 0) > 0 and p.get('against_votes', 0) > 0 and
                                  abs(p.get('for_votes', 0) - p.get('against_votes', 0)) / 
                                  (p.get('for_votes', 0) + p.get('against_votes', 0)) < 0.1),
            'low_participation': 1 if participation_rate < 0.1 else 0,
            'recent_failures': sum(1 for p in proposal_data 
                                 if p.get('status') == 'Failed' and 
                                 pd.Timestamp.now() - pd.Timestamp(p.get('end_date', '1970-01-01')) < 
                                 pd.Timedelta(days=30))
        }
        
        # Calculate overall governance risk (0-100 scale)
        governance_risk = min(
            100,
            20 * risk_factors['high_impact_changes'] +
            30 * risk_factors['high_controversy'] +
            30 * risk_factors['low_participation'] +
            20 * risk_factors['recent_failures']
        )
        
        return {
            'governance_risk': governance_risk,
            'risk_factors': risk_factors,
            'active_proposals': active_proposals,
            'total_votes': total_votes,
            'participation_rate': participation_rate
        }
    
    def analyze_market_conditions(
        self,
        price_data: pd.Series,
        volume_data: pd.Series,
        market_cap: float,
        btc_correlation: float = 0.7
    ) -> Dict:
        """Analyze market conditions and calculate market risk.
        
        Args:
            price_data: Historical price data
            volume_data: Historical trading volume data
            market_cap: Current market capitalization
            btc_correlation: Correlation with Bitcoin price movements (0-1)
            
        Returns:
            Dictionary containing market risk metrics and analysis
        """
        if len(price_data) < 2 or len(volume_data) < 2:
            raise ValueError("At least 2 data points are required for market analysis")
            
        # Calculate returns and volatility
        returns = price_data.pct_change().dropna()
        volatility = returns.std() * np.sqrt(365)  # Annualized volatility
        
        # Calculate volume metrics
        avg_volume = volume_data.mean()
        recent_volume = volume_data.iloc[-1]
        volume_ratio = recent_volume / avg_volume if avg_volume > 0 else 1.0
        
        # Calculate market risk factors (simplified)
        risk_factors = {
            'high_volatility': 1 if volatility > 0.5 else 0,  # 50% annualized vol threshold
            'low_liquidity': 1 if market_cap < 1_000_000_000 else 0,  # $1B market cap threshold
            'high_btc_correlation': 1 if btc_correlation > 0.8 else 0,
            'declining_volume': 1 if volume_ratio < 0.8 else 0  # 20% below average volume
        }
        
        # Calculate market risk score (0-100)
        market_risk = min(
            100,
            30 * risk_factors['high_volatility'] +
            25 * risk_factors['low_liquidity'] +
            25 * risk_factors['high_btc_correlation'] +
            20 * risk_factors['declining_volume']
        )
        
        return {
            'market_risk': market_risk,
            'volatility': volatility,
            'volume_ratio': volume_ratio,
            'market_cap': market_cap,
            'btc_correlation': btc_correlation,
            'risk_factors': risk_factors
        }
    
    def generate_recommendations(
        self, 
        risk_assessment: Dict,
        portfolio_exposure: Optional[Dict] = None
    ) -> List[str]:
        """Generate trading and risk management recommendations based on risk assessment.
        
        Args:
            risk_assessment: Dictionary containing risk assessment results
            portfolio_exposure: Optional dictionary of portfolio exposures by asset
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Overall risk level
        overall_risk = risk_assessment.get('overall_risk', 0)
        
        if overall_risk >= 70:
            recommendations.append("🔴 High Risk: Consider reducing exposure or implementing hedges")
            recommendations.append("🛡️ Add protective puts or buy downside protection")
            recommendations.append("📉 Set stop-loss orders below key support levels")
        elif overall_risk >= 40:
            recommendations.append("🟡 Medium Risk: Monitor positions closely")
            recommendations.append("📊 Consider taking partial profits on winning positions")
            recommendations.append("🔍 Watch for confirmation of trend continuation")
        else:
            recommendations.append("🟢 Low Risk: Favorable conditions for adding to positions")
            
        # Governance-specific recommendations
        governance_risk = risk_assessment.get('governance_risk', 0)
        if governance_risk >= 70:
            recommendations.append("🏛️ High governance risk: Review proposal details and voting patterns")
            if portfolio_exposure and portfolio_exposure.get('governance_token', 0) > 0.1:
                recommendations.append("⚖️ Reduce governance token exposure above 10% of portfolio")
        
        # Liquidity recommendations
        liquidity_risk = risk_assessment.get('liquidity_risk', 0)
        if liquidity_risk >= 70:
            recommendations.append("💧 High liquidity risk: Consider moving to more liquid assets")
            recommendations.append("📉 Use limit orders and avoid market orders")
        
        # Market condition recommendations
        market_risk = risk_assessment.get('market_risk', 0)
        if market_risk >= 70:
            recommendations.append("📈 High market risk: Increase cash position")
            recommendations.append("🔄 Diversify into non-correlated assets")
        
        # Technical risk recommendations
        technical_risk = risk_assessment.get('technical_risk', 0)
        if technical_risk >= 70:
            recommendations.append("⚙️ High technical risk: Wait for upgrade completion and audit")
            recommendations.append("🔒 Move funds to audited contracts or cold storage")
        
        return recommendations

# Example usage
if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Initialize risk assessor
    assessor = RiskAssessor()
    
    # Example: Calculate risk score
    risk_score = assessor.calculate_risk_score(
        technical_risk=65,
        governance_risk=45,
        market_risk=55,
        liquidity_risk=30
    )
    print(f"Overall Risk Score: {risk_score['overall_risk']:.1f} ({risk_score['risk_level']})")
    
    # Example: Generate recommendations
    recommendations = assessor.generate_recommendations(risk_score)
    print("\nRecommendations:")
    for rec in recommendations:
        print(f"- {rec}")
