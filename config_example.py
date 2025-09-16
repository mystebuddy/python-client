# MSB Aurora API Client Configuration Example
#
# Copy this file to config.py and update with your settings

# Required: Your MSB Aurora API key
# Get this from your account dashboard at https://my-ste-buddy.com
API_KEY = "your-api-key-here"

# Optional: Custom API base URL (use default for production)
# BASE_URL = "https://my-ste-buddy.com"

# Optional: Request timeout in seconds
# TIMEOUT = 30

# Optional: Enable debug logging
# DEBUG = False

# Example usage in your application:
"""
from config import API_KEY
from msb_aurora_api_client import MSBAuroraClient

client = MSBAuroraClient(API_KEY)
result = client.analyze_text("Your technical text here.")
"""