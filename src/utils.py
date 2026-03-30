#!/usr/bin/env python3
"""
Utility functions for zen-Scope-utils.
Provides data validation, formatting, and API helpers.
"""

import logging
import json
from typing import Dict, Any, List, Optional, Tuple
from decimal import Decimal, InvalidOperation
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


def create_session_with_retries(max_retries: int = 3, backoff_factor: float = 0.5) -> requests.Session:
    """
    Create a requests session with automatic retry logic.
    
    Args:
        max_retries: Maximum number of retry attempts.
        backoff_factor: Backoff factor for exponential retry delay.
    
    Returns:
        Configured requests.Session instance.
    """
    session = requests.Session()
    retry_strategy = Retry(
        total=max_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def validate_gas_price(gas_price: Any) -> bool:
    """
    Validate gas price value.
    
    Args:
        gas_price: Gas price value to validate.
    
    Returns:
        True if valid, False otherwise.
    """
    try:
        price = Decimal(str(gas_price))
        return price >= 0
    except (InvalidOperation, ValueError, TypeError):
        return False


def validate_network(network: str, allowed_networks: List[str]) -> bool:
    """
    Validate network name against allowed networks.
    
    Args:
        network: Network name to validate.
        allowed_networks: List of allowed network names.
    
    Returns:
        True if network is valid, False otherwise.
    """
    return network.lower() in [n.lower() for n in allowed_networks]


def format_gas_price_output(network: str, gas_price: float, unit: str = "gwei") -> Dict[str, Any]:
    """
    Format gas price data for output.
    
    Args:
        network: Network name.
        gas_price: Gas price value.
        unit: Unit of measurement (default: gwei).
    
    Returns:
        Formatted dictionary with network and gas price info.
    """
    return {
        "network": network,
        "gas_price": round(float(gas_price), 6),
        "unit": unit
    }


def format_tvl_output(protocol: str, tvl: float, change_24h: Optional[float] = None) -> Dict[str, Any]:
    """
    Format TVL data for output.
    
    Args:
        protocol: Protocol name.
        tvl: Total Value Locked.
        change_24h: Optional 24-hour change percentage.
    
    Returns:
        Formatted dictionary with TVL info.
    """
    output = {
        "protocol": protocol,
        "tvl": round(float(tvl), 2)
    }
    if change_24h is not None:
        output["change_24h_percent"] = round(float(change_24h), 2)
    return output


def format_price_output(token: str, price: float, change_24h: Optional[float] = None) -> Dict[str, Any]:
    """
    Format token price data for output.
    
    Args:
        token: Token symbol or name.
        price: Current price in USD.
        change_24h: Optional 24-hour change percentage.
    
    Returns:
        Formatted dictionary with price info.
    """
    output = {
        "token": token,
        "price_usd": round(float(price), 6)
    }
    if change_24h is not None:
        output["change_24h_percent"] = round(float(change_24h), 2)
    return output


def safe_json_dumps(data: Any, indent: int = 2) -> str:
    """
    Safely serialize data to JSON string.
    
    Args:
        data: Data to serialize.
        indent: JSON indentation level.
    
    Returns:
        JSON string representation.
    
    Raises:
        ValueError: If data cannot be serialized.
    """
    try:
        return json.dumps(data, indent=indent, default=str)
    except (TypeError, ValueError) as e:
        logger.error(f"JSON serialization error: {e}")
        raise ValueError(f"Cannot serialize data: {e}")


def extract_gas_price_from_rpc(rpc_response: Dict[str, Any]) -> Optional[float]:
    """
    Extract gas price from RPC response.
    
    Args:
        rpc_response: RPC response dictionary.
    
    Returns:
        Gas price in gwei or None if extraction fails.
    """
    try:
        if "result" not in rpc_response:
            return None
        gas_price_wei = int(rpc_response["result"], 16)
        gas_price_gwei = gas_price_wei / 1e9
        return gas_price_gwei
    except (KeyError, ValueError, TypeError) as e:
        logger.error(f"Error extracting gas price from RPC response: {e}")
        return None


def check_threshold(current_value: float, threshold: float, check_type: str = "above") -> bool:
    """
    Check if a value meets or exceeds a threshold.
    
    Args:
        current_value: Current value to check.
        threshold: Threshold value.
        check_type: Type of check - "above" or "below".
    
    Returns:
        True if threshold condition is met, False otherwise.
    """
    if check_type == "above":
        return current_value >= threshold
    elif check_type == "below":
        return current_value <= threshold
    return False
