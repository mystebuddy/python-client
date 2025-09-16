#!/usr/bin/env python3
"""
Test script for MSB Aurora API Client

This script provides unit tests and integration tests for the API client.
Run with: python test_api_client.py
"""

import unittest
import json
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the current directory to Python path so we can import our client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from msb_aurora_api_client import MSBAuroraClient, APIError, ValidationError
except ImportError as e:
    print(f"Error importing client: {e}")
    print("Make sure msb_aurora_api_client.py is in the same directory")
    sys.exit(1)


class TestMSBAuroraClient(unittest.TestCase):
    """Test cases for the MSB Aurora API client."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.api_key = "test-api-key-12345"
        self.base_url = "https://test.my-ste-buddy.com"
        self.client = MSBAuroraClient(self.api_key, self.base_url)
    
    def test_client_initialization(self):
        """Test client initialization with different parameters."""
        # Test with default URL
        client1 = MSBAuroraClient("test-key")
        self.assertEqual(client1.base_url, "https://my-ste-buddy.com")
        self.assertEqual(client1.api_key, "test-key")
        
        # Test with custom URL
        client2 = MSBAuroraClient("test-key", "https://custom.example.com/")
        self.assertEqual(client2.base_url, "https://custom.example.com")
        
        # Test headers are set correctly
        self.assertEqual(self.client.session.headers['X-API-Key'], self.api_key)
        self.assertEqual(self.client.session.headers['Content-Type'], 'application/json')
    
    def test_input_validation(self):
        """Test input validation for analyze_text method."""
        # Test empty string
        with self.assertRaises(ValidationError):
            self.client.analyze_text("")
        
        # Test None input
        with self.assertRaises(ValidationError):
            self.client.analyze_text(None)
        
        # Test non-string input
        with self.assertRaises(ValidationError):
            self.client.analyze_text(123)
        
        # Test whitespace-only input
        with self.assertRaises(ValidationError):
            self.client.analyze_text("   \n  \t  ")
    
    @patch('requests.Session.post')
    def test_successful_api_call(self, mock_post):
        """Test successful API call with mocked response."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "sentences": [
                {
                    "sentence": "Test sentence.",
                    "wordcount": 2,
                    "error": False,
                    "ispassive": False
                }
            ],
            "total_word_count": 2
        }
        mock_post.return_value = mock_response
        
        # Test API call
        result = self.client.analyze_text("Test sentence.")
        
        # Verify the call was made correctly
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        
        # Check URL
        self.assertEqual(call_args[0][0], f"{self.base_url}/api/v1/msbtxttag")
        
        # Check payload
        expected_payload = {"text": "Test sentence."}
        self.assertEqual(call_args[1]['json'], expected_payload)
        
        # Check result
        self.assertIn("sentences", result)
        self.assertEqual(len(result["sentences"]), 1)
    
    @patch('requests.Session.post')
    def test_api_error_handling(self, mock_post):
        """Test handling of various API error responses."""
        test_cases = [
            (401, {"detail": "invalid_key"}, "Invalid or inactive API key"),
            (413, {"detail": "token_limit_exceeded", "max_tokens": 10000}, "Text too long"),
            (400, {"detail": "Invalid JSON"}, "Bad request"),
            (500, {}, "Server error"),
        ]
        
        for status_code, response_data, expected_error in test_cases:
            with self.subTest(status_code=status_code):
                mock_response = Mock()
                mock_response.status_code = status_code
                mock_response.json.return_value = response_data
                mock_response.text = json.dumps(response_data)
                mock_post.return_value = mock_response
                
                with self.assertRaises(APIError) as context:
                    self.client.analyze_text("Test text.")
                
                self.assertIn(expected_error.lower(), str(context.exception).lower())
    
    @patch('requests.Session.post')
    def test_network_error_handling(self, mock_post):
        """Test handling of network-related errors."""
        import requests
        
        # Test timeout error
        mock_post.side_effect = requests.exceptions.Timeout()
        with self.assertRaises(APIError) as context:
            self.client.analyze_text("Test text.")
        self.assertIn("timed out", str(context.exception))
        
        # Test connection error
        mock_post.side_effect = requests.exceptions.ConnectionError()
        with self.assertRaises(APIError) as context:
            self.client.analyze_text("Test text.")
        self.assertIn("Failed to connect", str(context.exception))
    
    def test_violations_summary(self):
        """Test the get_violations_summary method."""
        # Sample API response data
        sample_result = {
            "sentences": [
                {
                    "sentence": "This is written in passive voice.",
                    "wordcount": 7,
                    "error": True,
                    "ispassive": True,
                    "word_count_violation": False,
                    "cluster_nouns": []
                },
                {
                    "sentence": "Remove the component carefully and systematically disconnect all electrical connections.",
                    "wordcount": 11,
                    "error": True,
                    "ispassive": False,
                    "word_count_violation": True,
                    "cluster_nouns": ["electrical connections"]
                },
                {
                    "sentence": "Good sentence.",
                    "wordcount": 2,
                    "error": False,
                    "ispassive": False,
                    "word_count_violation": False,
                    "cluster_nouns": []
                }
            ]
        }
        
        summary = self.client.get_violations_summary(sample_result)
        
        # Check summary structure
        self.assertEqual(summary['total_sentences'], 3)
        self.assertEqual(summary['sentences_with_errors'], 2)
        self.assertEqual(summary['total_words'], 20)  # 7 + 11 + 2
        
        # Check violation types
        self.assertEqual(summary['violation_types']['passive_voice'], 1)
        self.assertEqual(summary['violation_types']['word_count'], 1)
        self.assertEqual(summary['violation_types']['noun_clusters'], 1)
        
        # Check common issues
        self.assertIn("passive_voice: 1 instances", summary['common_issues'])
        self.assertIn("word_count: 1 instances", summary['common_issues'])


class TestIntegration(unittest.TestCase):
    """Integration tests that require actual API access."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        # Get API key from environment variable for integration tests
        self.api_key = os.environ.get('MSB_AURORA_API_KEY')
        if not self.api_key:
            self.skipTest("MSB_AURORA_API_KEY environment variable not set")
        
        self.client = MSBAuroraClient(self.api_key)
    
    def test_real_api_call(self):
        """Test actual API call (requires valid API key)."""
        try:
            result = self.client.analyze_text("Remove the cover and disconnect the cables.")
            
            # Basic structure checks
            self.assertIn('sentences', result)
            self.assertIsInstance(result['sentences'], list)
            
            if result['sentences']:
                sentence = result['sentences'][0]
                self.assertIn('sentence', sentence)
                self.assertIn('wordcount', sentence)
                self.assertIn('error', sentence)
            
            print(f"✅ Integration test passed - analyzed {len(result['sentences'])} sentences")
            
        except APIError as e:
            if "Invalid or inactive API key" in str(e):
                self.skipTest("Invalid API key provided for integration test")
            else:
                raise


def run_tests():
    """Run all tests with proper reporting."""
    print("MSB Aurora API Client - Test Suite")
    print("=" * 50)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add unit tests
    suite.addTests(loader.loadTestsFromTestCase(TestMSBAuroraClient))
    
    # Add integration tests if API key is available
    if os.environ.get('MSB_AURORA_API_KEY'):
        print("🔗 API key found - including integration tests")
        suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    else:
        print("⚠️  No API key found - skipping integration tests")
        print("   Set MSB_AURORA_API_KEY environment variable to run integration tests")
    
    print()
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print(f"❌ {len(result.failures)} failures, {len(result.errors)} errors")
        return False
    
    return True


if __name__ == '__main__':
    # Allow running specific test methods
    if len(sys.argv) > 1:
        unittest.main()
    else:
        success = run_tests()
        sys.exit(0 if success else 1)