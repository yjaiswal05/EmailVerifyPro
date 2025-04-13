import os
import subprocess
import json
from flask import Flask, render_template, request, jsonify

# Create the Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key")

@app.route('/')
def index():
    """Render the landing page"""
    return render_template('index.html')

@app.route('/verify', methods=['POST'])
def verify_domain():
    """API endpoint to verify email domain"""
    if not request.json or 'domain' not in request.json:
        return jsonify({'error': 'Missing domain parameter'}), 400
    
    domain = request.json['domain'].strip()
    
    if not domain:
        return jsonify({'error': 'Domain cannot be empty'}), 400
    
    # Run the Go program to verify the domain
    try:
        # Execute the Go program with the domain as an argument
        result = subprocess.run(['go', 'run', 'emailverifier.go', domain], 
                               capture_output=True, text=True, timeout=15)
        
        if result.returncode != 0:
            return jsonify({'error': f'Verification failed: {result.stderr}'}), 500
        
        # Parse the output
        output = result.stdout.strip()
        if not output:
            return jsonify({'error': 'No data received from verifier'}), 500
        
        # Parse CSV-like output from the Go program
        parts = output.split(',')
        if len(parts) == 6:
            response = {
                'domain': parts[0],
                'hasMX': parts[1].lower() == 'true',
                'hasSPF': parts[2].lower() == 'true',
                'hasDMARC': parts[3].lower() == 'true',
                'spfRecord': parts[4],
                'dmarcRecord': parts[5]
            }
            return jsonify(response)
        else:
            return jsonify({'error': 'Invalid response format from verifier'}), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Verification timed out'}), 504
    except Exception as e:
        return jsonify({'error': f'An unexpected error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
