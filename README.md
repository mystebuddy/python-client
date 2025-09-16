# MSB Aurora v1 API Client

A Python client library and example script for integrating with the MSB Aurora v1 ASD-STE100 compliance API.

## Overview

MSB Aurora v1 is a Simplified Technical English (STE) compliance analyzer that helps technical writers ensure their documentation meets ASD-STE100 standards. This client provides an easy way to integrate STE analysis into your Python applications.

## Features

- ✅ **Complete STE Analysis**: Analyzes text for all major ASD-STE100 violations
- ✅ **Easy Integration**: Simple Python class with comprehensive error handling  
- ✅ **Detailed Results**: Sentence-by-sentence analysis with specific violation types
- ✅ **Rate Limiting Friendly**: Built-in delays and respectful API usage
- ✅ **Production Ready**: Proper error handling, logging, and validation

## Quick Start

### 1. Installation

```bash
# Clone or download the client script
git clone [your-repo-url]
cd msb-aurora-api-client

# Install required dependencies
pip install requests
```

### 2. Get Your API Key

1. Sign up for an account at [MSB Aurora](https://my-ste-buddy.com)
2. Subscribe to a paid plan (API access requires active subscription)
3. Get your API key from the account dashboard

### 3. Basic Usage

```python
from msb_aurora_api_client import MSBAuroraClient, APIError

# Initialize client with your API key
client = MSBAuroraClient("your-api-key-here")

# Analyze text
try:
    result = client.analyze_text("Remove the cover and disconnect the cables.")
    
    # Get summary of violations
    summary = client.get_violations_summary(result)
    print(f"Found {summary['sentences_with_errors']} sentences with violations")
    
except APIError as e:
    print(f"API Error: {e}")
```

### 4. Run the Example

```bash
# Update the API_KEY variable in the script
python msb_aurora_api_client.py
```

## API Response Format

The API returns detailed analysis results in the following format:

```json
{
  "sentences": [
    {
      "sentence": "Remove the cover carefully and disconnect all cables.",
      "wordcount": 8,
      "charactercount": 52,
      "error": false,
      "ispassive": false,
      "word_count_violation": false,
      "classification": "Procedural",
      "cluster_nouns": [],
      "words": [
        {
          "word": "Remove",
          "status": "Approved",
          "pos": "Verb",
          "meaning": "To take away",
          "alternatives": [],
          "is_error": false
        }
        // ... more words
      ]
    }
    // ... more sentences
  ],
  "total_word_count": 8,
  "processing_time": 0.45
}
```

## Violation Types

The API detects various ASD-STE100 violations:

| Violation Type | Description |
|----------------|-------------|
| `passive_voice` | Use of passive voice constructions |
| `word_count` | Sentences exceeding recommended word limits |
| `noun_clusters` | Multiple nouns used together without clear relationships |
| `complex_verb_tenses` | Use of complex tenses instead of simple forms |
| `one_main_idea` | Sentences with multiple independent ideas |
| `unapproved_words` | Words not in the approved STE dictionary |

## Error Handling

The client handles various error conditions:

```python
try:
    result = client.analyze_text(text)
except APIError as e:
    if "Invalid or inactive API key" in str(e):
        # Handle authentication error
        print("Please check your API key")
    elif "Text too long" in str(e):
        # Handle token limit exceeded
        print("Text exceeds maximum length")
    else:
        # Handle other API errors
        print(f"API error: {e}")
except ValidationError as e:
    # Handle input validation errors
    print(f"Invalid input: {e}")
```

## Rate Limits and Best Practices

- **Token Limits**: External API allows ~10,000 tokens per request
- **Rate Limiting**: Be respectful with request frequency
- **Text Preparation**: Clean text of control characters before sending
- **Error Handling**: Always implement proper error handling for production use

## Advanced Usage

### Batch Processing

```python
texts = [
    "First technical procedure to analyze.",
    "Second procedure with potential violations.",
    "Third example of technical documentation."
]

results = []
for text in texts:
    try:
        result = client.analyze_text(text)
        results.append(result)
        time.sleep(1)  # Respectful delay between requests
    except APIError as e:
        print(f"Failed to analyze text: {e}")
```

### Custom Analysis

```python
def analyze_document(client, document_text):
    """Analyze a complete document and return detailed report."""
    result = client.analyze_text(document_text)
    summary = client.get_violations_summary(result)
    
    report = {
        'total_sentences': summary['total_sentences'],
        'violation_rate': summary['sentences_with_errors'] / summary['total_sentences'],
        'most_common_violations': summary['common_issues'][:3],
        'improvement_suggestions': []
    }
    
    # Add specific suggestions based on violations
    if 'passive_voice' in summary['violation_types']:
        report['improvement_suggestions'].append("Convert passive voice to active voice")
    
    if 'word_count' in summary['violation_types']:
        report['improvement_suggestions'].append("Break long sentences into shorter ones")
    
    return report
```

## Integration Examples

### Web Application Integration

```python
from flask import Flask, request, jsonify
from msb_aurora_api_client import MSBAuroraClient

app = Flask(__name__)
client = MSBAuroraClient("your-api-key")

@app.route('/analyze', methods=['POST'])
def analyze_endpoint():
    text = request.json.get('text')
    try:
        result = client.analyze_text(text)
        return jsonify(result)
    except APIError as e:
        return jsonify({'error': str(e)}), 400
```

### CLI Tool Integration

```python
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description='Analyze text for STE compliance')
    parser.add_argument('text', help='Text to analyze')
    parser.add_argument('--api-key', required=True, help='MSB Aurora API key')
    
    args = parser.parse_args()
    
    client = MSBAuroraClient(args.api_key)
    try:
        result = client.analyze_text(args.text)
        summary = client.get_violations_summary(result)
        
        if summary['sentences_with_errors'] > 0:
            print(f"❌ Found {summary['sentences_with_errors']} violations")
            sys.exit(1)
        else:
            print("✅ No violations found")
            sys.exit(0)
    except APIError as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

## Requirements

- Python 3.7 or higher
- `requests` library
- Valid MSB Aurora API key with active subscription

## Support

- **Documentation**: [MSB Aurora Documentation](https://my-ste-buddy.com/docs)
- **API Reference**: [API Documentation](https://my-ste-buddy.com/api-docs)
- **Support**: [Contact Support](https://my-ste-buddy.com/support)
- **ASD-STE100 Guide**: [STE Specification](https://my-ste-buddy.com/ste-guide)

## License

MIT License - See LICENSE file for details

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Changelog

### v1.0.0
- Initial release
- Complete API client implementation
- Comprehensive error handling
- Example usage and documentation
