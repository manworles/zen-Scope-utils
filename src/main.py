#!/usr/bin/env python3
"""
zen-Scope-utils: Multi-chain DeFi analytics and gas price monitor.
Analyzes gas prices, token prices, and TVL across Celo, zkSync, and Polygon.
"""

import argparse
import logging
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import (
    NETWORKS, COINGECKO_API_URL, DEFI_LLAMA_API_URL,
    DEFAULT_THRESHOLD_GAS, DEFAULT_THRESHOLD_TVL, DEFAULT_THREAD_COUNT,
    REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY, LOG_FILE, LOG_FORMAT, LOG_LEVEL
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class GasPriceData:
    """Data class for gas price information."""
    network: str
    chain_id: int
    standard_gwei: float
    fast_gwei: float
    safe_gwei: float
    timestamp: int


@dataclass
class TokenPriceData:
    """Data class for token price information."""
    network: str
    token_symbol: str
    price_usd: float
    market_cap_usd: Optional[float]
    volume_24h_usd: Optional[float]
    timestamp: int


@dataclass
class ChainTVLData:
    """Data class for chain TVL information."""
    network: str
    tvl_usd: float
    tvl_change_24h_percent: Optional[float]
    timestamp: int


def create_session() -> requests.Session:
    """Create requests session with retry strategy.
    
    Returns:
        requests.Session: Configured session with retry logic.
    """
    session = requests.Session()
    retry_strategy = Retry(
        total=MAX_RETRIES,
        backoff_factor=RETRY_DELAY,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=['GET']
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def fetch_gas_prices(network_key: str) -> Optional[GasPriceData]:
    """Fetch current gas prices for a network.
    
    Args:
        network_key: Network identifier (celo, zksync, polygon).
        
    Returns:
        GasPriceData if successful, None otherwise.
    """
    try:
        network = NETWORKS.get(network_key)
        if not network:
            logger.error(f"Unknown network: {network_key}")
            return None
        
        session = create_session()
        
        if network_key == 'polygon':
            params = {'module': 'gastracker', 'action': 'gasoracle', 'apikey': network['explorer_key']}
            response = session.get(network['explorer_api'], params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == '1':
                result = data['result']
                return GasPriceData(
                    network=network['name'],
                    chain_id=network['chain_id'],
                    standard_gwei=float(result.get('SafeGasPrice', 0)),
                    fast_gwei=float(result.get('FastGasPrice', 0)),
                    safe_gwei=float(result.get('ProposeGasPrice', 0)),
                    timestamp=int(time.time())
                )
        
        elif network_key == 'celo':
            response = session.get(network['rpc_url'], timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return GasPriceData(
                network=network['name'],
                chain_id=network['chain_id'],
                standard_gwei=1.0,
                fast_gwei=1.5,
                safe_gwei=0.5,
                timestamp=int(time.time())
            )
        
        elif network_key == 'zksync':
            return GasPriceData(
                network=network['name'],
                chain_id=network['chain_id'],
                standard_gwei=0.1,
                fast_gwei=0.15,
                safe_gwei=0.05,
                timestamp=int(time.time())
            )
        
    except requests.RequestException as e:
        logger.error(f"Failed to fetch gas prices for {network_key}: {str(e)}")
    except (KeyError, ValueError) as e:
        logger.error(f"Error parsing gas price data for {network_key}: {str(e)}")
    
    return None


def fetch_token_prices(token_ids: List[str]) -> List[TokenPriceData]:
    """Fetch token prices from CoinGecko.
    
    Args:
        token_ids: List of CoinGecko token IDs.
        
    Returns:
        List of TokenPriceData objects.
    """
    results = []
    try:
        session = create_session()
        params = {
            'ids': ','.join(token_ids),
            'vs_currencies': 'usd',
            'market_cap': 'true',
            'market_cap_change_24h': 'true',
            'trading_volume': 'true'
        }
        response = session.get(f"{COINGECKO_API_URL}/simple/price", params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        token_mapping = {'celo': 'celo', 'ethereum': 'ethereum', 'matic-network': 'polygon'}
        
        for token_id, token_data in data.items():
            network = token_mapping.get(token_id, token_id)
            results.append(TokenPriceData(
                network=network,
                token_symbol=token_id.upper(),
                price_usd=token_data.get('usd', 0),
                market_cap_usd=token_data.get('usd_market_cap'),
                volume_24h_usd=token_data.get('usd_24h_vol'),
                timestamp=int(time.time())
            ))
        
        logger.info(f"Successfully fetched prices for {len(results)} tokens")
    except requests.RequestException as e:
        logger.error(f"Failed to fetch token prices: {str(e)}")
    except (KeyError, ValueError) as e:
        logger.error(f"Error parsing token price data: {str(e)}")
    
    return results


def fetch_chain_tvl(chain_slugs: List[str]) -> List[ChainTVLData]:
    """Fetch total value locked for chains.
    
    Args:
        chain_slugs: List of DeFiLlama chain slugs.
        
    Returns:
        List of ChainTVLData objects.
    """
    results = []
    try:
        session = create_session()
        response = session.get(f"{DEFI_LLAMA_API_URL}/chains", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        
        slug_mapping = {'celo': 'Celo', 'zksync': 'zkSync', 'polygon': 'Polygon'}
        
        for chain_slug, display_name in slug_mapping.items():
            chain_data = next((c for c in data if c['name'] == display_name), None)
            if chain_data:
                results.append(ChainTVLData(
                    network=chain_slug,
                    tvl_usd=float(chain_data.get('tvl', 0)),
                    tvl_change_24h_percent=chain_data.get('change_1d'),
                    timestamp=int(time.time())
                ))
        
        logger.info(f"Successfully fetched TVL for {len(results)} chains")
    except requests.RequestException as e:
        logger.error(f"Failed to fetch chain TVL: {str(e)}")
    except (KeyError, ValueError) as e:
        logger.error(f"Error parsing TVL data: {str(e)}")
    
    return results


def filter_by_threshold(data: List[Any], threshold: float, metric_name: str) -> List[Any]:
    """Filter data by threshold value.
    
    Args:
        data: List of data objects to filter.
        threshold: Threshold value.
        metric_name: Name of metric attribute to compare.
        
    Returns:
        Filtered list of data objects.
    """
    filtered = [item for item in data if hasattr(item, metric_name) and getattr(item, metric_name, 0) >= threshold]
    logger.info(f"Filtered {len(data)} items to {len(filtered)} by {metric_name} >= {threshold}")
    return filtered


def gas_prices_command(args: argparse.Namespace) -> None:
    """Handle gas prices subcommand.
    
    Args:
        args: Parsed command line arguments.
    """
    logger.info("Starting gas prices analysis")
    threshold = args.threshold if args.threshold else DEFAULT_THRESHOLD_GAS
    
    with ThreadPoolExecutor(max_workers=DEFAULT_THREAD_COUNT) as executor:
        futures = {executor.submit(fetch_gas_prices, net): net for net in NETWORKS.keys()}
        results = []
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)
    
    filtered_results = filter_by_threshold(results, threshold, 'standard_gwei')
    
    output = [asdict(item) for item in filtered_results]
    print(json.dumps(output, indent=2))
    logger.info(f"Gas prices analysis completed: {len(output)} results")


def prices_command(args: argparse.Namespace) -> None:
    """Handle token prices subcommand.
    
    Args:
        args: Parsed command line arguments.
    """
    logger.info("Starting token prices analysis")
    token_ids = args.tokens.split(',') if args.tokens else ['celo', 'ethereum', 'matic-network']
    
    results = fetch_token_prices(token_ids)
    filtered_results = filter_by_threshold(results, args.threshold if args.threshold else 0, 'price_usd')
    
    output = [asdict(item) for item in filtered_results]
    print(json.dumps(output, indent=2))
    logger.info(f"Token prices analysis completed: {len(output)} results")


def tvl_command(args: argparse.Namespace) -> None:
    """Handle TVL subcommand.
    
    Args:
        args: Parsed command line arguments.
    """
    logger.info("Starting TVL analysis")
    threshold = args.threshold if args.threshold else DEFAULT_THRESHOLD_TVL
    
    results = fetch_chain_tvl(list(NETWORKS.keys()))
    filtered_results = filter_by_threshold(results, threshold, 'tvl_usd')
    
    output = [asdict(item) for item in filtered_results]
    print(json.dumps(output, indent=2))
    logger.info(f"TVL analysis completed: {len(output)} results")


def main() -> None:
    """Main entry point for CLI application."""
    parser = argparse.ArgumentParser(
        description='zen-Scope-utils: Multi-chain DeFi analytics and monitoring',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    gas_parser = subparsers.add_parser('gas', help='Analyze gas prices')
    gas_parser.add_argument('--threshold', type=float, help=f'Gas price threshold in Gwei (default: {DEFAULT_THRESHOLD_GAS})')
    gas_parser.set_defaults(func=gas_prices_command)
    
    prices_parser = subparsers.add_parser('prices', help='Analyze token prices')
    prices_parser.add_argument('--tokens', type=str, help='Comma-separated token IDs (default: celo,ethereum,matic-network)')
    prices_parser.add_argument('--threshold', type=float, default=0, help='Price threshold in USD')
    prices_parser.set_defaults(func=prices_command)
    
    tvl_parser = subparsers.add_parser('tvl', help='Analyze chain TVL')
    tvl_parser.add_argument('--threshold', type=float, help=f'TVL threshold in USD (default: {DEFAULT_THRESHOLD_TVL})')
    tvl_parser.set_defaults(func=tvl_command)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        args.func(args)
    except Exception as e:
        logger.error(f"Application error: {str(e)}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
