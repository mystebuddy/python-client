#!/usr/bin/env python3
"""
MSB Aurora v1 API Client Example

This script demonstrates how to use the MSB Aurora v1 external API for ASD-STE100 
(Simplified Technical English) compliance analysis.

Requirements:
- Python 3.7+
- requests library (pip install requests)
- Valid MSB Aurora API key with active subscription

Usage:
    python msb_aurora_api_client.py

Author: MSB Aurora Development Team
Version: 1.0.0
License: MIT
"""

import json
import sys
import time
from typing import Dict, List, Optional, Any

try:
    import requests
except ImportError:
    print("Error: 'requests' library not found. Install it with: pip install requests")
    sys.exit(1)


class MSBAuroraClient:
    """
    Client for interacting with the MSB Aurora v1 ASD-STE100 compliance API.
    
    This client provides methods to analyze text for Simplified Technical English
    compliance violations and retrieve detailed analysis results.
    """
    
    def __init__(self, api_key: str, base_url: str = "https://my-ste-buddy.com"):
        """
        Initialize the MSB Aurora API client.
        
        Args:
            api_key (str): Your MSB Aurora API key (from your account dashboard)
            base_url (str): The base URL for the API (default: https://my-ste-buddy.com)
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.api_endpoint = f"{self.base_url}/api/v1/msbtxttag"
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-API-Key': self.api_key,
            'User-Agent': 'MSB-Aurora-Python-Client/1.0.0'
        })
    
    def analyze_text(self, text: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Analyze text for ASD-STE100 compliance violations.
        
        Args:
            text (str): The text to analyze (max ~10,000 tokens)
            timeout (int): Request timeout in seconds (default: 30)
            
        Returns:
            Dict[str, Any]: Analysis results containing violations and suggestions
            
        Raises:
            APIError: If the API request fails
            ValidationError: If the input text is invalid
        """
        if not text or not isinstance(text, str):
            raise ValidationError("Text must be a non-empty string")
        
        if len(text.strip()) == 0:
            raise ValidationError("Text cannot be empty or whitespace only")
        
        # Prepare request payload
        payload = {
            "text": text
        }
        
        try:
            response = self.session.post(
                self.api_endpoint,
                json=payload,
                timeout=timeout
            )
            
            # Handle different response status codes
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                raise APIError("Invalid or inactive API key. Please check your credentials.")
            elif response.status_code == 413:
                error_data = response.json()
                max_tokens = error_data.get('max_tokens', 'unknown')
                raise APIError(f"Text too long. Maximum {max_tokens} tokens allowed.")
            elif response.status_code == 400:
                error_data = response.json()
                detail = error_data.get('detail', 'Invalid request')
                raise APIError(f"Bad request: {detail}")
            elif response.status_code >= 500:
                raise APIError(f"Server error ({response.status_code}). Please try again later.")
            else:
                raise APIError(f"Unexpected error ({response.status_code}): {response.text}")
                
        except requests.exceptions.Timeout:
            raise APIError(f"Request timed out after {timeout} seconds")
        except requests.exceptions.ConnectionError:
            raise APIError("Failed to connect to the API. Please check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request failed: {str(e)}")
    
    def get_violations_summary(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract a summary of violations from the analysis result.
        
        Args:
            analysis_result (Dict[str, Any]): Result from analyze_text()
            
        Returns:
            Dict[str, Any]: Summary containing counts and violation types
        """
        summary = {
            'total_sentences': 0,
            'sentences_with_errors': 0,
            'total_words': 0,
            'violation_types': {},
            'common_issues': []
        }
        
        sentences = analysis_result.get('sentences', [])
        summary['total_sentences'] = len(sentences)
        
        for sentence in sentences:
            summary['total_words'] += sentence.get('wordcount', 0)
            
            if sentence.get('error', False):
                summary['sentences_with_errors'] += 1
            
            # Count specific violation types
            if sentence.get('ispassive', False):
                summary['violation_types']['passive_voice'] = summary['violation_types'].get('passive_voice', 0) + 1
            
            if sentence.get('word_count_violation', False):
                summary['violation_types']['word_count'] = summary['violation_types'].get('word_count', 0) + 1
            
            if sentence.get('cluster_nouns'):
                summary['violation_types']['noun_clusters'] = summary['violation_types'].get('noun_clusters', 0) + 1
            
            # Check for rule-specific violations
            for key, value in sentence.items():
                if key.endswith('_violation') and value:
                    rule_name = key.replace('_violation', '')
                    summary['violation_types'][rule_name] = summary['violation_types'].get(rule_name, 0) + 1
        
        # Identify common issues
        for violation_type, count in summary['violation_types'].items():
            if count > 0:
                summary['common_issues'].append(f"{violation_type}: {count} instances")
        
        return summary


class APIError(Exception):
    """Exception raised for API-related errors."""
    pass


class ValidationError(Exception):
    """Exception raised for input validation errors."""
    pass


def main():
    """
    Example usage of the MSB Aurora API client.
    
    This function demonstrates how to:
    1. Initialize the client with an API key
    2. Analyze sample text
    3. Process and display results
    4. Handle errors gracefully
    """
    
    # Example API key (replace with your actual key)
    API_KEY = "your-api-key-here"
    
    # Initialize the client
    client = MSBAuroraClient(API_KEY)
    
    # Sample technical text with potential STE violations
    sample_texts = [
        # Example 1: Simple procedural text
        "Remove the cover carefully and disconnect all cables.",
        
        # Example 2: Text with potential violations
        "The technician should carefully remove the protective covering that has been installed over the electrical components and then systematically disconnect each of the cables that are connected to the main circuit board.",
        
        # Example 3: Passive voice example
        "The system is configured by the administrator and maintenance should be performed regularly.",
        
        # Example 4: Complex technical documentation
        """Install the software by following these steps:
        1. Download the installation package from the official website.
        2. Run the installer with administrator privileges.
        3. Follow the on-screen instructions to complete the setup.
        4. Restart your computer when prompted."""
    ]
    
    print("MSB Aurora v1 API Client Example")
    print("=" * 50)
    print()
    
    # Check if user needs to update API key
    if API_KEY == "your-api-key-here":
        print("⚠️  Please update the API_KEY variable with your actual MSB Aurora API key")
        print("   You can find your API key in your MSB Aurora account dashboard")
        print()
        return
    
    for i, text in enumerate(sample_texts, 1):
        print(f"📝 Example {i}:")
        print(f"Text: {text[:100]}{'...' if len(text) > 100 else ''}")
        print()
        
        try:
            # Analyze the text
            print("🔍 Analyzing text...")
            start_time = time.time()
            
            result = client.analyze_text(text)
            
            analysis_time = time.time() - start_time
            print(f"✅ Analysis completed in {analysis_time:.2f} seconds")
            
            # Get violation summary
            summary = client.get_violations_summary(result)
            
            # Display results
            print(f"📊 Summary:")
            print(f"   - Total sentences: {summary['total_sentences']}")
            print(f"   - Sentences with violations: {summary['sentences_with_errors']}")
            print(f"   - Total words: {summary['total_words']}")
            
            if summary['common_issues']:
                print(f"   - Common issues: {', '.join(summary['common_issues'])}")
            else:
                print(f"   - ✅ No violations found!")
            
            print()
            
            # Show detailed violations for first example
            if i == 1 and summary['sentences_with_errors'] > 0:
                print("🔍 Detailed Analysis (First Example):")
                sentences = result.get('sentences', [])
                for j, sentence in enumerate(sentences, 1):
                    if sentence.get('error', False):
                        print(f"   Sentence {j}: {sentence.get('sentence', '')}")
                        
                        # Show specific violations
                        if sentence.get('ispassive', False):
                            print(f"     ⚠️  Passive voice detected")
                        
                        if sentence.get('word_count_violation', False):
                            print(f"     ⚠️  Word count violation ({sentence.get('wordcount', 0)} words)")
                        
                        if sentence.get('cluster_nouns'):
                            print(f"     ⚠️  Noun clusters: {', '.join(sentence['cluster_nouns'])}")
                
                print()
        
        except APIError as e:
            print(f"❌ API Error: {e}")
            print()
        except ValidationError as e:
            print(f"❌ Validation Error: {e}")
            print()
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print()
        
        # Add delay between requests to be respectful to the API
        if i < len(sample_texts):
            time.sleep(1)
    
    print("📚 Additional Resources:")
    print("   - MSB Aurora Documentation: https://my-ste-buddy.com/docs")
    print("   - ASD-STE100 Specification: https://my-ste-buddy.com/ste-guide")
    print("   - API Support: https://my-ste-buddy.com/support")


if __name__ == "__main__":
    main()