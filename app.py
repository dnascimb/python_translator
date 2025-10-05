from flask import Flask, jsonify
from datetime import datetime

app = Flask(__name__)

@app.route('/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'translator-api'
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)