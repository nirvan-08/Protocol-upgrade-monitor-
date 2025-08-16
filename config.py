"""
Configuration settings for the Protocol Upgrade Monitoring System.
"""
# App Configuration
DEBUG = False
CACHE_TTL = 300  # 5 minutes
LOG_LEVEL = 'INFO'

# Feature Flags - All enabled by default with mock data
ENABLE_SENTIMENT_ANALYSIS = True
ENABLE_VOLATILITY_FORECASTING = True
ENABLE_LIQUIDITY_ANALYSIS = True

# Network configurations for mock data
NETWORKS = {
    "ethereum": {
        "name": "Ethereum",
        "chain_id": 1,
        "native_token": "ETH",
    },
    "polygon": {
        "name": "Polygon",
        "chain_id": 137,
        "native_token": "MATIC",
    },
    "arbitrum": {
        "name": "Arbitrum",
        "chain_id": 42161,
        "native_token": "ETH",
    },
}

# Protocol configurations
PROTOCOLS = {
    "aave": {
        "name": "Aave",
        "addresses": {
            "ethereum": "0x7d2768dE32b0b80b7a3454c06BdAc94A69DDc7A9",  # Aave V2 LendingPool
            "polygon": "0x8dFf5E27EA6b7AC08EbFcD9fBd8Ee214b8107Fd4",  # Aave V3 Pool
            "arbitrum": "0x794a61358D6845594F94dc1DB02A252b5b4814aD",  # Aave V3 Pool
        },
        "governance": {
            "type": "Aave Governance",
            "contract": "0xEC568fffba86c094cf06b22134B23074DFE2252c",  # AAVE Governance
            "proposal_url": "https://app.aave.com/governance/proposal/"
        }
    },
    "uniswap": {
        "name": "Uniswap",
        "addresses": {
            "ethereum": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984",  # UNI Token
        },
        "governance": {
            "type": "Uniswap Governance",
            "contract": "0x5e4be8Bc9637f0E0261F658F8c858Fb4F207B273",  # UNI Governance
            "proposal_url": "https://app.uniswap.org/#/vote/"
        }
    },
    # Add more protocols as needed
}

# Default parameters
DEFAULT_PARAMS = {
    "volatility_window": 30,  # days
    "liquidity_forecast_days": 7,
    "risk_update_interval": 3600,  # seconds
    "max_workers": 5,
    "cache_ttl": 300,  # seconds
}

# Risk model parameters
RISK_PARAMETERS = {
    "weights": {
        "technical": 0.3,
        "governance": 0.25,
        "market": 0.25,
        "liquidity": 0.2,
    },
    "thresholds": {
        "high_risk": 70,
        "medium_risk": 40,
    }
}

# UI Configuration
UI_CONFIG = {
    "theme": {
        "primary_color": "#636EFA",
        "secondary_color": "#EF553B",
        "background_color": "#0E1117",
        "text_color": "#F5F5F5",
    },
    "refresh_interval": 300,  # seconds
}

# Logging configuration
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "standard",
            "stream": "ext://sys.stdout"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": "DEBUG",
            "formatter": "standard",
            "filename": "app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "encoding": "utf8"
        }
    },
    "loggers": {
        "": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": True
        },
        "__main__": {
            "handlers": ["console", "file"],
            "level": "DEBUG",
            "propagate": False
        },
    }
}
