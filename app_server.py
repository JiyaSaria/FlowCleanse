"""
Simple Flask web UI for the Data Cleaning Pipeline
Displays the dashboard with real-time results
"""

from flask import Flask, render_template_string, jsonify, request
import json
import os
from pathlib import Path
from datetime import datetime

app = Flask(__name__)

# Load results
def load_results():
    results_file = Path("./demo_output/demo_results.json")
    if results_file.exists():
        with open(results_file, 'r') as f:
            return json.load(f)
    return []

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Cleaning Pipeline Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        
        header p {
            font-size: 1.1rem;
            opacity: 0.9;
        }
        
        .content {
            padding: 30px;
        }
        
        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: bold;
            margin: 10px 0;
        }
        
        .metric-label {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        
        .records {
            margin-top: 30px;
        }
        
        .record {
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .record:hover {
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }
        
        .record-url {
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
            word-break: break-all;
        }
        
        .record-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
            margin-bottom: 10px;
            font-size: 0.9rem;
        }
        
        .stat {
            background: white;
            padding: 10px;
            border-radius: 4px;
        }
        
        .stat-label {
            color: #666;
            font-size: 0.8rem;
            margin-bottom: 5px;
        }
        
        .stat-value {
            color: #667eea;
            font-weight: bold;
        }
        
        .pii-badge {
            display: inline-block;
            background: #dc3545;
            color: white;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.8rem;
            margin-right: 5px;
            margin-top: 5px;
        }
        
        .pii-clean {
            display: inline-block;
            background: #28a745;
            color: white;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.8rem;
            margin-top: 5px;
        }
        
        .detail {
            display: none;
            background: white;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 20px;
            margin-top: 10px;
        }
        
        .detail.show {
            display: block;
        }
        
        .detail-section {
            margin-bottom: 20px;
        }
        
        .detail-title {
            font-weight: bold;
            color: #667eea;
            margin-bottom: 10px;
            font-size: 1.1rem;
        }
        
        .metadata-list {
            background: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
            font-size: 0.9rem;
        }
        
        .metadata-list div {
            padding: 5px 0;
        }
        
        .redacted-text {
            background: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
            font-style: italic;
            color: #666;
            white-space: pre-wrap;
            word-break: break-word;
        }
        
        footer {
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 0.9rem;
            border-top: 1px solid #ddd;
        }
        
        .section-title {
            font-size: 1.5rem;
            color: #333;
            margin-bottom: 20px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #999;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🧹 Data Cleaning Pipeline</h1>
            <p>Real-Time Medical & Healthcare Data Processing Dashboard</p>
        </header>
        
        <div class="content">
            <div id="app"></div>
        </div>
        
        <footer>
            <p>Real-Time Data Cleaning Pipeline | Apache Spark • SparkNLP • Kafka</p>
            <p id="timestamp"></p>
        </footer>
    </div>
    
    <script>
        function formatBytes(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
        }
        
        async function loadDashboard() {
            const response = await fetch('/api/results');
            const data = await response.json();
            
            if (!data.results || data.results.length === 0) {
                document.getElementById('app').innerHTML = `
                    <div class="loading">
                        <p>No data available. Run the demo first:</p>
                        <code>python demo.py</code>
                    </div>
                `;
                return;
            }
            
            const stats = data.stats;
            let html = `
                <div class="metrics">
                    <div class="metric-card">
                        <div class="metric-label">Total Records</div>
                        <div class="metric-value">${stats.total_records}</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">PII Instances Found</div>
                        <div class="metric-value">${stats.total_pii_detected}</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Data Reduction</div>
                        <div class="metric-value">${stats.avg_compression}%</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Bytes Cleaned</div>
                        <div class="metric-value">${formatBytes(stats.total_bytes_cleaned)}</div>
                    </div>
                </div>
                
                <div class="section-title">Processed Records</div>
                <div class="records">
            `;
            
            data.results.forEach((record, idx) => {
                const piiTypes = Object.keys(record.pii_detected);
                const hasPII = piiTypes.length > 0;
                const compression = 100 * (1 - record.cleaned_length / Math.max(record.original_length, 1));
                
                html += `
                    <div class="record" onclick="toggleDetail(${idx})">
                        <div class="record-url">📄 ${record.url}</div>
                        <div class="record-stats">
                            <div class="stat">
                                <div class="stat-label">Original</div>
                                <div class="stat-value">${formatBytes(record.original_length)}</div>
                            </div>
                            <div class="stat">
                                <div class="stat-label">Cleaned</div>
                                <div class="stat-value">${formatBytes(record.cleaned_length)}</div>
                            </div>
                            <div class="stat">
                                <div class="stat-label">Compression</div>
                                <div class="stat-value">${compression.toFixed(1)}%</div>
                            </div>
                        </div>
                `;
                
                if (hasPII) {
                    piiTypes.forEach(piiType => {
                        const count = record.pii_detected[piiType].length;
                        html += `<span class="pii-badge">🔐 ${piiType}: ${count}</span>`;
                    });
                } else {
                    html += `<span class="pii-clean">✓ No PII Detected</span>`;
                }
                
                html += `
                        <div class="detail" id="detail-${idx}">
                            <div class="detail-section">
                                <div class="detail-title">📋 Metadata</div>
                                <div class="metadata-list">
                `;
                
                if (record.metadata.title) {
                    html += `<div><strong>Title:</strong> ${record.metadata.title}</div>`;
                }
                if (record.metadata.headers.length > 0) {
                    html += `<div><strong>Headers:</strong> ${record.metadata.headers.join(', ')}</div>`;
                }
                if (record.metadata.paragraphs.length > 0) {
                    html += `<div><strong>Paragraphs:</strong> ${record.metadata.paragraphs.length} found</div>`;
                }
                
                html += `
                                </div>
                            </div>
                `;
                
                if (hasPII) {
                    html += `
                        <div class="detail-section">
                            <div class="detail-title">🔍 PII Detected</div>
                            <div class="metadata-list">
                    `;
                    piiTypes.forEach(piiType => {
                        html += `<div><strong>${piiType}:</strong> ${record.pii_detected[piiType].join(', ')}</div>`;
                    });
                    html += `
                            </div>
                        </div>
                    `;
                }
                
                html += `
                            <div class="detail-section">
                                <div class="detail-title">✏️ Redacted Text</div>
                                <div class="redacted-text">${record.redacted_text.substring(0, 200)}...</div>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            html += `
                </div>
            `;
            
            document.getElementById('app').innerHTML = html;
            document.getElementById('timestamp').innerHTML = new Date().toLocaleString();
        }
        
        function toggleDetail(idx) {
            const detail = document.getElementById(`detail-${idx}`);
            detail.classList.toggle('show');
        }
        
        // Load on page load
        loadDashboard();
        
        // Refresh every 5 seconds
        setInterval(loadDashboard, 5000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/results')
def api_results():
    results = load_results()
    
    # Calculate stats
    stats = {
        'total_records': len(results),
        'total_pii_detected': 0,
        'pii_types': set(),
        'total_bytes_cleaned': 0,
        'avg_compression': 0
    }
    
    original_sizes = []
    cleaned_sizes = []
    
    for record in results:
        if 'pii_detected' in record:
            stats['total_pii_detected'] += len(record['pii_detected'])
            for pii_type in record['pii_detected'].keys():
                stats['pii_types'].add(pii_type)
        
        if 'original_length' in record and 'cleaned_length' in record:
            original_sizes.append(record['original_length'])
            cleaned_sizes.append(record['cleaned_length'])
    
    if original_sizes and cleaned_sizes:
        stats['total_bytes_cleaned'] = sum(original_sizes) - sum(cleaned_sizes)
        stats['avg_compression'] = round((1 - sum(cleaned_sizes) / sum(original_sizes)) * 100, 2)
    
    stats['pii_types'] = list(stats['pii_types'])
    
    return jsonify({
        'results': results,
        'stats': stats
    })

if __name__ == '__main__':
    print("🚀 Starting Dashboard at http://localhost:5000")
    print("Press Ctrl+C to stop")
    app.run(debug=False, port=5000, host='localhost')
