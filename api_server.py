#!/usr/bin/env python3
"""
Web API Server for Chain Confusion Resolver
Provides REST API endpoints for Vibecode/Blink/Cursor AI integration
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from chain_resolver import (
    ChainDetector,
    TransactionFetcher
)
from response_rewriter import ResponseRewriter
import traceback
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Chain Confusion Resolver API'
    }), 200


@app.route('/analyze', methods=['POST'])
def analyze_transaction():
    """
    Analyze a transaction hash
    
    Request body:
    {
        "tx_hash": "0x..."
    }
    
    Returns:
    {
        "success": true/false,
        "data": {
            "explanation": "...",
            "one_line_summary": "...",
            "chain": "...",
            "status": "success/failed",
            ...
        },
        "error": "..."
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        tx_hash = data.get('tx_hash', '').strip()
        
        if not tx_hash:
            return jsonify({
                'success': False,
                'error': 'Transaction hash is required'
            }), 400
        
        # Validate hash
        is_valid, error = ChainDetector.validate_tx_hash(tx_hash)
        if not is_valid:
            return jsonify({
                'success': False,
                'error': error
            }), 400
        
        # Detect chain
        chain, error = ChainDetector.detect_chain(tx_hash)
        if chain == 'unknown':
            return jsonify({
                'success': False,
                'error': error or 'Could not detect chain'
            }), 404
        
        # Fetch transaction
        fetcher = TransactionFetcher()
        tx_info, error = fetcher.fetch_transaction(tx_hash, chain)
        
        if not tx_info:
            return jsonify({
                'success': False,
                'error': error or 'Could not fetch transaction'
            }), 404
        
        # Rewrite response into human-friendly format
        rewriter = ResponseRewriter()
        rewritten_response = rewriter.rewrite_response(tx_info)
        
        return jsonify({
            'success': True,
            'data': rewritten_response
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}',
            'traceback': traceback.format_exc() if app.debug else None
        }), 500


@app.route('/analyze', methods=['GET'])
def analyze_transaction_get():
    """
    Analyze a transaction hash via GET request
    
    Query parameters:
    - tx_hash: Transaction hash to analyze
    """
    tx_hash = request.args.get('tx_hash', '').strip()
    
    if not tx_hash:
        return jsonify({
            'success': False,
            'error': 'Transaction hash is required (use ?tx_hash=0x...)'
        }), 400
    
    # Create a POST-like request internally
    data = {'tx_hash': tx_hash}
    request._cached_json = data
    return analyze_transaction()


@app.route('/', methods=['GET'])
def index():
    """API documentation endpoint"""
    return jsonify({
        'service': 'Chain Confusion Resolver API',
        'version': '1.0.0',
        'endpoints': {
            'GET /': 'This documentation',
            'GET /health': 'Health check',
            'POST /analyze': 'Analyze transaction (JSON body: {"tx_hash": "0x..."})',
            'GET /analyze': 'Analyze transaction (query param: ?tx_hash=0x...)'
        },
        'example_request': {
            'method': 'POST',
            'url': '/analyze',
            'body': {
                'tx_hash': '0x1234...'
            }
        },
        'example_response': {
            'success': True,
            'data': {
                'explanation': 'Full explanation...',
                'one_line_summary': 'Concise summary...',
                'chain': 'Ethereum',
                'status': 'success',
                'fee_eth': '0.003',
                '...': '...'
            }
        }
    }), 200


if __name__ == '__main__':
    # Run the API server
    print("=" * 60)
    print("Chain Confusion Resolver API Server")
    print("=" * 60)
    print("\nStarting server on http://localhost:5000")
    print("API Documentation: http://localhost:5000/")
    print("Health Check: http://localhost:5000/health")
    print("\nExample usage:")
    print("  curl -X POST http://localhost:5000/analyze \\")
    print("    -H 'Content-Type: application/json' \\")
    print("    -d '{\"tx_hash\": \"0x...\"}'")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
