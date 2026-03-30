#!/usr/bin/env python3
"""
Unit tests for zen-Scope-utils main module and utilities.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
from decimal import Decimal

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import (
    create_session_with_retries,
    validate_gas_price,
    validate_network,
    format_gas_price_output,
    format_tvl_output,
    format_price_output,
    safe_json_dumps,
    extract_gas_price_from_rpc,
    check_threshold
)


class TestValidationFunctions(unittest.TestCase):
    """Test validation utility functions."""

    def test_validate_gas_price_valid(self):
        """Test gas price validation with valid values."""
        self.assertTrue(validate_gas_price(50.5))
        self.assertTrue(validate_gas_price("100"))
        self.assertTrue(validate_gas_price(0))
        self.assertTrue(validate_gas_price(Decimal("25.75")))

    def test_validate_gas_price_invalid(self):
        """Test gas price validation with invalid values."""
        self.assertFalse(validate_gas_price(-10))
        self.assertFalse(validate_gas_price("invalid"))
        self.assertFalse(validate_gas_price(None))
        self.assertFalse(validate_gas_price([]))

    def test_validate_network_valid(self):
        """Test network validation with valid networks."""
        networks = ["celo", "zksync", "polygon"]
        self.assertTrue(validate_network("celo", networks))
        self.assertTrue(validate_network("ZKSYNC", networks))
        self.assertTrue(validate_network("Polygon", networks))

    def test_validate_network_invalid(self):
        """Test network validation with invalid networks."""
        networks = ["celo", "zksync", "polygon"]
        self.assertFalse(validate_network("ethereum", networks))
        self.assertFalse(validate_network("arbitrum", networks))


class TestFormattingFunctions(unittest.TestCase):
    """Test output formatting utility functions."""

    def test_format_gas_price_output(self):
        """Test gas price output formatting."""
        result = format_gas_price_output("celo", 50.123456)
        self.assertEqual(result["network"], "celo")
        self.assertEqual(result["gas_price"], 50.123456)
        self.assertEqual(result["unit"], "gwei")

    def test_format_tvl_output_without_change(self):
        """Test TVL output formatting without change data."""
        result = format_tvl_output("Aave", 1000000.50)
        self.assertEqual(result["protocol"], "Aave")
        self.assertEqual(result["tvl"], 1000000.5)
        self.assertNotIn("change_24h_percent", result)

    def test_format_tvl_output_with_change(self):
        """Test TVL output formatting with change data."""
        result = format_tvl_output("Curve", 5000000, 2.5)
        self.assertEqual(result["protocol"], "Curve")
        self.assertEqual(result["tvl"], 5000000.0)
        self.assertEqual(result["change_24h_percent"], 2.5)

    def test_format_price_output(self):
        """Test token price output formatting."""
        result = format_price_output("CELO", 0.654321, -1.25)
        self.assertEqual(result["token"], "CELO")
        self.assertEqual(result["price_usd"], 0.654321)
        self.assertEqual(result["change_24h_percent"], -1.25)


class TestDataExtraction(unittest.TestCase):
    """Test data extraction utility functions."""

    def test_extract_gas_price_from_rpc_valid(self):
        """Test gas price extraction from valid RPC response."""
        rpc_response = {"result": "0x174876e800"}  # 100 gwei in hex
        result = extract_gas_price_from_rpc(rpc_response)
        self.assertIsNotNone(result)
        self.assertEqual(result, 100.0)

    def test_extract_gas_price_from_rpc_missing_result(self):
        """Test gas price extraction with missing result field."""
        rpc_response = {"error": "Invalid request"}
        result = extract_gas_price_from_rpc(rpc_response)
        self.assertIsNone(result)

    def test_extract_gas_price_from_rpc_invalid_hex(self):
        """Test gas price extraction with invalid hex value."""
        rpc_response = {"result": "invalid"}
        result = extract_gas_price_from_rpc(rpc_response)
        self.assertIsNone(result)


class TestThresholdChecking(unittest.TestCase):
    """Test threshold checking utility functions."""

    def test_check_threshold_above(self):
        """Test threshold checking with above condition."""
        self.assertTrue(check_threshold(100, 50, "above"))
        self.assertTrue(check_threshold(50, 50, "above"))
        self.assertFalse(check_threshold(25, 50, "above"))

    def test_check_threshold_below(self):
        """Test threshold checking with below condition."""
        self.assertTrue(check_threshold(25, 50, "below"))
        self.assertTrue(check_threshold(50, 50, "below"))
        self.assertFalse(check_threshold(100, 50, "below"))


class TestSessionCreation(unittest.TestCase):
    """Test session creation utility functions."""

    def test_create_session_with_retries(self):
        """Test that session is created with proper retry configuration."""
        session = create_session_with_retries(max_retries=3, backoff_factor=0.5)
        self.assertIsNotNone(session)
        self.assertTrue(hasattr(session, "get"))
        self.assertTrue(hasattr(session, "post"))


class TestSafeJsonDumps(unittest.TestCase):
    """Test safe JSON serialization utility."""

    def test_safe_json_dumps_valid(self):
        """Test JSON serialization with valid data."""
        data = {"network": "celo", "gas_price": 50.5}
        result = safe_json_dumps(data)
        self.assertIsInstance(result, str)
        parsed = json.loads(result)
        self.assertEqual(parsed["network"], "celo")

    def test_safe_json_dumps_with_decimal(self):
        """Test JSON serialization with Decimal values."""
        data = {"value": Decimal("10.5")}
        result = safe_json_dumps(data)
        self.assertIsInstance(result, str)
        self.assertIn("10.5", result)


if __name__ == "__main__":
    unittest.main()
