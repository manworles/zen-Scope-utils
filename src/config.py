import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

# Network Configuration
NETWORKS: Dict[str, Dict[str, Any]] = {
    'celo': {
        'chain_id': 42220,
        'rpc_url': 'https://forno.celo.org',
        'explorer_api': 'https://api.celoscan.io/api',
        'explorer_key': os.getenv('CELOSCAN_API_KEY', ''),
        'name': 'Celo Mainnet'
    },
    'zksync': {
        'chain_id': 324,
        'rpc_url': 'https://mainnet.era.zksync.io',
        'explorer_api': 'https://api.zksync.io/api',
        'explorer_key': os.getenv('ZKSYNC_API_KEY', ''),
        'name': 'zkSync Era Mainnet'
    },
    'polygon': {
        'chain_id': 137,
        'rpc_url': os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com'),
        'explorer_api': 'https://api.polygonscan.com/api',
        'explorer_key': os.getenv('POLYGONSCAN_API_KEY', ''),
        'name': 'Polygon Mainnet'
    }
}

# API Configuration
COINGECKO_API_URL = 'https://api.coingecko.com/api/v3'
DEFILLAMA_API_URL = 'https://api.llama.fi'

# Default Configuration
DEFAULT_THRESHOLD_GAS = 50.0
DEFAULT_THRESHOLD_TVL = 1000000.0
DEFAULT_THREAD_COUNT = 3
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
RETRY_DELAY = 1

# Logging Configuration
LOG_FILE = 'zen_scope_utils.log'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'
