#!/usr/bin/env python3
"""
Flask API for Universal Sentiment Analysis
"""

from flask import Flask, request, jsonify, render_template_string
from universal_sentiment_analyzer import UniversalSentimentAnalyzer
from google_news_sentiment_analyzer import GoogleNewsSentimentAnalyzer
import json
import os
from datetime import datetime
import pandas as pd

app = Flask(__name__)

# Reddit API credentials
REDDIT_CREDENTIALS = {
    'client_id': 'wctcj7m-eSnrNMQlK-Jhqw',
    'client_secret': 'm2bhP4UdcnVxww5j0zWQzQLkLiOX2A',
    'user_agent': 'Universal sentiment analysis API by u/test'
}

@app.route('/')
def index():
    """Serve the main HTML interface"""
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Universal Company Sentiment Analyzer</title>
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
            display: flex;
            align-items: center;
            justify-content: center;
            color: #333;
        }

        .container {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            text-align: center;
            max-width: 600px;
            width: 90%;
        }

        .header {
            margin-bottom: 30px;
        }

        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .header p {
            font-size: 1.2rem;
            color: #666;
        }

        .search-container {
            margin-bottom: 30px;
        }

        .search-box {
            width: 100%;
            padding: 15px 20px;
            font-size: 1.1rem;
            border: 2px solid #e0e0e0;
            border-radius: 50px;
            outline: none;
            transition: all 0.3s ease;
            margin-bottom: 20px;
        }

        .search-box:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        .analyze-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            font-size: 1.1rem;
            border-radius: 50px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: bold;
        }

        .analyze-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }

        .analyze-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .loading {
            display: none;
            margin-top: 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .loading-text {
            color: #666;
            font-size: 1rem;
        }

        .examples {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
        }

        .examples h3 {
            margin-bottom: 15px;
            color: #333;
        }

        .example-keywords {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            justify-content: center;
        }

        .example-keyword {
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            padding: 8px 16px;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }

        .example-keyword:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }

        .error {
            background: #ffebee;
            color: #c62828;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            display: none;
        }

        .success {
            background: #e8f5e8;
            color: #2e7d32;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            display: none;
        }

        .dashboard-link {
            display: inline-block;
            background: linear-gradient(135deg, #34C759 0%, #30D158 100%);
            color: white;
            text-decoration: none;
            padding: 12px 30px;
            border-radius: 25px;
            font-weight: bold;
            margin-top: 15px;
            transition: all 0.3s ease;
        }

        .dashboard-link:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(52, 199, 89, 0.3);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Reddit Analyzer</h1>
            <p>Analyze Reddit sentiment for any keyword across 8 key topics</p>
            <div style="margin-top: 20px; display: flex; justify-content: center; gap: 10px;">
                <a href="/news" style="background: linear-gradient(135deg, #5192f5 0%, #1c65d6 100%); color: white; padding: 10px 22px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 1rem; display: flex; align-items: center; box-shadow: 0 2px 7px rgba(44,91,239,0.16);">
                    📰 News Analyzer
                </a>
                <a href="/" style="background: linear-gradient(135deg, #5192f5 0%, #1c65d6 100%); color: white; padding: 10px 22px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 1rem; display: flex; align-items: center; box-shadow: 0 2px 7px rgba(44,91,239,0.12);">
                    🔗 Reddit Analyzer
                </a>
            </div>
        </div>

        <form id="analysisForm" class="search-container">
            <input 
                type="text" 
                id="keywordInput" 
                class="search-box" 
                placeholder="Enter keyword (e.g., Tesla, iPhone, AI, Crypto...)" 
                required
            >
            <button type="submit" class="analyze-btn" id="analyzeBtn">
                Analyze Sentiment
            </button>
        </form>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <div class="loading-text">Analyzing Reddit sentiment... This may take a few minutes.</div>
        </div>

        <div class="error" id="error"></div>
        <div class="success" id="success"></div>

        <div class="examples">
            <h3>Try these keywords:</h3>
            <div class="example-keywords">
                <span class="example-keyword" onclick="fillKeyword('Tesla')">Tesla</span>
                <span class="example-keyword" onclick="fillKeyword('Apple')">Apple</span>
                <span class="example-keyword" onclick="fillKeyword('Microsoft')">Microsoft</span>
                <span class="example-keyword" onclick="fillKeyword('Google')">Google</span>
                <span class="example-keyword" onclick="fillKeyword('Amazon')">Amazon</span>
                <span class="example-keyword" onclick="fillKeyword('Meta')">Meta</span>
                <span class="example-keyword" onclick="fillKeyword('Netflix')">Netflix</span>
                <span class="example-keyword" onclick="fillKeyword('NVIDIA')">NVIDIA</span>
                <span class="example-keyword" onclick="fillKeyword('Samsung')">Samsung</span>
                <span class="example-keyword" onclick="fillKeyword('Greencom')">Greencom</span>
                <span class="example-keyword" onclick="fillKeyword('AI')">AI</span>
                <span class="example-keyword" onclick="fillKeyword('Crypto')">Crypto</span>
            </div>
        </div>
    </div>

    <script>
        function fillKeyword(keyword) {
            document.getElementById('keywordInput').value = keyword;
        }

        document.getElementById('analysisForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const keyword = document.getElementById('keywordInput').value.trim();
            if (!keyword) {
                showError('Please enter a keyword');
                return;
            }

            const analyzeBtn = document.getElementById('analyzeBtn');
            const loading = document.getElementById('loading');
            const error = document.getElementById('error');
            const success = document.getElementById('success');

            // Hide previous messages
            error.style.display = 'none';
            success.style.display = 'none';

            // Show loading state
            analyzeBtn.disabled = true;
            loading.style.display = 'block';

            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ keyword: keyword })
                });

                const data = await response.json();

                if (response.ok) {
                    // Create success message with proper structure
                    const successMessage = document.createElement('div');
                    successMessage.className = 'success-message';
                    successMessage.textContent = `Analysis completed for '${keyword}'! Generated dashboard with ${data.total_items} items analyzed.`;
                    
                    // Create dashboard link
                    const dashboardLink = document.createElement('a');
                    dashboardLink.href = `/dashboard/${keyword}`;
                    dashboardLink.className = 'dashboard-link';
                    dashboardLink.textContent = `View ${keyword} Dashboard`;
                    dashboardLink.target = '_blank';
                    
                    // Clear and populate success container
                    success.innerHTML = '';
                    success.appendChild(successMessage);
                    success.appendChild(dashboardLink);
                    success.style.display = 'block';
                } else {
                    showError(data.error || 'Analysis failed. Please try again.');
                }
            } catch (err) {
                showError('Network error. Please check your connection and try again.');
            } finally {
                analyzeBtn.disabled = false;
                loading.style.display = 'none';
            }
        });

        function showError(message) {
            const error = document.getElementById('error');
            error.textContent = message;
            error.style.display = 'block';
        }

        function showSuccess(message) {
            const success = document.getElementById('success');
            success.textContent = message;
            success.style.display = 'block';
        }
    </script>
</body>
</html>
    ''')

@app.route('/analyze', methods=['POST'])
def analyze_keyword():
    """Analyze sentiment for a given keyword"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({'error': 'Keyword is required'}), 400
        
        print(f"Starting analysis for keyword: {keyword}")
        
        # Create analyzer
        analyzer = UniversalSentimentAnalyzer(keyword)
        
        # Setup Reddit API
        if not analyzer.setup_reddit_api(**REDDIT_CREDENTIALS):
            return jsonify({'error': 'Failed to connect to Reddit API'}), 500
        
        # Run analysis with higher limits for 2025 data
        result = analyzer.run_analysis(limit_per_subreddit=100, save_results=True)
        
        if not result:
            return jsonify({'error': 'No data found for this keyword'}), 404
        
        # Handle different return values from run_analysis
        if len(result) == 4:
            topic_scores, monthly_stats, csv_filename, json_filename = result
        elif len(result) == 2:
            topic_scores, monthly_stats = result
            csv_filename, json_filename = None, None
        else:
            return jsonify({'error': 'Unexpected analysis result format'}), 500
        
        # Calculate overall sentiment
        total_weight = sum(data['count'] for data in topic_scores.values())
        weighted_sum = sum(data['mean'] * data['count'] for data in topic_scores.values())
        overall_sentiment = weighted_sum / total_weight if total_weight > 0 else 0
        
        return jsonify({
            'success': True,
            'keyword': keyword,
            'total_items': len(analyzer.collected_data),
            'overall_sentiment': overall_sentiment,
            'topic_count': len(topic_scores),
            'csv_file': csv_filename,
            'json_file': json_filename
        })
        
    except Exception as e:
        print(f"Error in analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/dashboard/<keyword>')
def serve_dashboard(keyword):
    """Serve the generated dashboard for a keyword"""
    try:
        # Find the most recent files for this keyword
        keyword_lower = keyword.lower()
        
        # Look for CSV files
        csv_files = [f for f in os.listdir('.') if f.startswith(f"{keyword_lower}_sentiment_data_") and f.endswith('.csv')]
        json_files = [f for f in os.listdir('.') if f.startswith(f"{keyword_lower}_sentiment_scores_") and f.endswith('.json')]
        
        if not csv_files or not json_files:
            return f"<h1>Dashboard not found for '{keyword}'</h1><p>Please run the analysis first.</p>", 404
        
        # Get the most recent files
        csv_file = sorted(csv_files)[-1]
        json_file = sorted(json_files)[-1]
        
        # Generate dashboard HTML
        dashboard_html = generate_dashboard_html(keyword, csv_file, json_file)
        
        return dashboard_html
        
    except Exception as e:
        return f"<h1>Error loading dashboard</h1><p>{str(e)}</p>", 500

def generate_dashboard_html(keyword, csv_file, json_file):
    """Generate the dashboard HTML for a keyword"""
    try:
        # Read data
        df = pd.read_csv(csv_file)
        with open(json_file, 'r') as f:
            sentiment_scores = json.load(f)
        
        # Get keyword posts for recent mentions
        posts_df = df[df['type'] == 'post'].copy()
        keyword_posts = posts_df[
            (posts_df['title'].str.contains(keyword, case=False, na=False)) |
            (posts_df['text'].str.contains(keyword, case=False, na=False))
        ].copy()
        keyword_posts_sorted = keyword_posts.sort_values('created_utc', ascending=False)
        recent_5_posts = keyword_posts_sorted.head(5)
        
        # Calculate detailed monthly sentiment for 2025
        df['datetime'] = pd.to_datetime(df['created_utc'], unit='s')
        df['month_year'] = df['datetime'].dt.to_period('M')
        
        # Filter for 2025 data only
        df_2025 = df[df['datetime'].dt.year == 2025].copy()
        
        if len(df_2025) > 0:
            monthly_stats = df_2025.groupby('month_year').agg({
                'sentiment_combined': ['mean', 'count', 'std', 'min', 'max']
            }).round(3)
            monthly_stats.columns = ['mean_sentiment', 'count', 'std_sentiment', 'min_sentiment', 'max_sentiment']
            monthly_stats = monthly_stats.reset_index()
            monthly_stats['month_str'] = monthly_stats['month_year'].astype(str)
            monthly_data = {row['month_str']: {
                'mean': float(row['mean_sentiment']), 
                'count': int(row['count']),
                'std': float(row['std_sentiment']) if pd.notna(row['std_sentiment']) else 0.0,
                'min': float(row['min_sentiment']),
                'max': float(row['max_sentiment'])
            } for _, row in monthly_stats.iterrows()}
        else:
            # Fallback to all data if no 2025 data found
            monthly_stats = df.groupby('month_year').agg({
                'sentiment_combined': ['mean', 'count', 'std', 'min', 'max']
            }).round(3)
            monthly_stats.columns = ['mean_sentiment', 'count', 'std_sentiment', 'min_sentiment', 'max_sentiment']
            monthly_stats = monthly_stats.reset_index()
            monthly_stats['month_str'] = monthly_stats['month_year'].astype(str)
            monthly_data = {row['month_str']: {
                'mean': float(row['mean_sentiment']), 
                'count': int(row['count']),
                'std': float(row['std_sentiment']) if pd.notna(row['std_sentiment']) else 0.0,
                'min': float(row['min_sentiment']),
                'max': float(row['max_sentiment'])
            } for _, row in monthly_stats.iterrows()}
        
        # Calculate overall sentiment
        total_weight = sum(data['count'] for data in sentiment_scores.values())
        weighted_sum = sum(data['mean'] * data['count'] for data in sentiment_scores.values())
        overall_sentiment = weighted_sum / total_weight if total_weight > 0 else 0
        
        # Keyword-specific color scheme
        color_schemes = {
            'tesla': {'primary': '#00D4AA', 'secondary': '#00A8CC'},
            'apple': {'primary': '#007AFF', 'secondary': '#5856D6'},
            'microsoft': {'primary': '#00BCF2', 'secondary': '#0078D4'},
            'google': {'primary': '#4285F4', 'secondary': '#34A853'},
            'amazon': {'primary': '#FF9900', 'secondary': '#146EB4'},
            'meta': {'primary': '#1877F2', 'secondary': '#42A5F5'},
            'netflix': {'primary': '#E50914', 'secondary': '#B81D13'},
            'nvidia': {'primary': '#76B900', 'secondary': '#5A9F00'},
            'samsung': {'primary': '#1428A0', 'secondary': '#1E3A8A'},
            'sony': {'primary': '#003791', 'secondary': '#004F9F'},
            'greencom': {'primary': '#00D4AA', 'secondary': '#00A8CC'},
            'ai': {'primary': '#667eea', 'secondary': '#764ba2'},
            'crypto': {'primary': '#FFD700', 'secondary': '#FFA500'}
        }
        
        keyword_lower = keyword.lower()
        colors = color_schemes.get(keyword_lower, {'primary': '#667eea', 'secondary': '#764ba2'})
        
        # Generate HTML (this would be a very long string, so I'll create it in a separate function)
        return create_dashboard_html(keyword, overall_sentiment, sentiment_scores, monthly_data, recent_5_posts, df, colors)
        
    except Exception as e:
        return f"<h1>Error generating dashboard</h1><p>{str(e)}</p>"

def create_dashboard_html(keyword, overall_sentiment, sentiment_scores, monthly_data, recent_posts, df, colors):
    """Create the complete dashboard HTML"""
    from dashboard_generator import generate_complete_dashboard_html
    return generate_complete_dashboard_html(keyword, overall_sentiment, sentiment_scores, monthly_data, recent_posts, df, colors)

@app.route('/news')
def news_analyzer():
    """Serve the Google News sentiment analyzer interface"""
    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>News Analyzer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            max-width: 600px;
            width: 100%;
            text-align: center;
        }

        .header {
            margin-bottom: 30px;
        }

        .header h1 {
            color: #333;
            font-size: 2.5rem;
            margin-bottom: 10px;
            font-weight: 700;
        }

        .header p {
            color: #666;
            font-size: 1.1rem;
            line-height: 1.6;
        }

        .search-container {
            margin-bottom: 30px;
        }

        .search-box {
            width: 100%;
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 1.1rem;
            outline: none;
            transition: border-color 0.3s ease;
            margin-bottom: 15px;
        }

        .search-box:focus {
            border-color: #667eea;
        }

        .analyze-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 25px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-bottom: 20px;
        }

        .analyze-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
        }

        .analyze-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .loading {
            display: none;
            margin-top: 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .loading-text {
            color: #666;
            font-size: 1rem;
        }

        .examples {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
        }

        .examples h3 {
            margin-bottom: 15px;
            color: #333;
        }

        .example-keywords {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            justify-content: center;
        }

        .example-keyword {
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            padding: 8px 16px;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }

        .example-keyword:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }

        .error {
            background: #ffebee;
            color: #c62828;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            display: none;
        }

        .success {
            background: #e8f5e8;
            color: #2e7d32;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            display: none;
            text-align: center;
        }

        .success-message {
            margin-bottom: 15px;
            font-size: 1rem;
            line-height: 1.4;
        }

        .dashboard-link {
            background: linear-gradient(135deg, #34c759 0%, #30d158 100%);
            color: white;
            text-decoration: none;
            padding: 12px 30px;
            border-radius: 25px;
            font-weight: bold;
            margin-top: 15px;
            transition: all 0.3s ease;
            display: inline-block;
        }

        .dashboard-link:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(52, 199, 89, 0.3);
        }

        .back-link {
            position: absolute;
            top: 20px;
            left: 20px;
            color: white;
            text-decoration: none;
            font-weight: 600;
            padding: 10px 20px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 20px;
            transition: all 0.3s ease;
        }

        .back-link:hover {
            background: rgba(255, 255, 255, 0.3);
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <a href="/" class="back-link">← Back to Reddit Analyzer</a>
    
    <div class="container">
        <div class="header">
            <h1>News Analyzer</h1>
            <p>Analyze sentiment from latest news articles using Google News RSS</p>
        </div>
        <div style="margin-bottom: 24px; display: flex; justify-content: center; gap: 10px;">
            <a href="/news" style="background: linear-gradient(135deg, #5192f5 0%, #1c65d6 100%); color: white; padding: 10px 22px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 1rem; display: flex; align-items: center; box-shadow: 0 2px 7px rgba(44,91,239,0.16);">
                📰 News Analyzer
            </a>
            <a href="/" style="background: linear-gradient(135deg, #5192f5 0%, #1c65d6 100%); color: white; padding: 10px 22px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 1rem; display: flex; align-items: center; box-shadow: 0 2px 7px rgba(44,91,239,0.12);">
                🔗 Reddit Analyzer
            </a>
        </div>

        <form id="analysisForm" class="search-container">
            <input 
                type="text" 
                id="keywordInput" 
                class="search-box" 
                placeholder="Enter keyword (e.g., Tesla, Apple, AI, Crypto...)" 
                required
            >
            <button type="submit" class="analyze-btn" id="analyzeBtn">
                Analyze News Sentiment
            </button>
        </form>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <div class="loading-text">Analyzing Google News sentiment... This may take a minute.</div>
        </div>

        <div class="error" id="error"></div>
        <div class="success" id="success"></div>

        <div class="examples">
            <h3>Try these keywords:</h3>
            <div class="example-keywords">
                <span class="example-keyword" onclick="fillKeyword('Tesla')">Tesla</span>
                <span class="example-keyword" onclick="fillKeyword('Apple')">Apple</span>
                <span class="example-keyword" onclick="fillKeyword('Microsoft')">Microsoft</span>
                <span class="example-keyword" onclick="fillKeyword('Google')">Google</span>
                <span class="example-keyword" onclick="fillKeyword('Amazon')">Amazon</span>
                <span class="example-keyword" onclick="fillKeyword('Meta')">Meta</span>
                <span class="example-keyword" onclick="fillKeyword('Netflix')">Netflix</span>
                <span class="example-keyword" onclick="fillKeyword('NVIDIA')">NVIDIA</span>
                <span class="example-keyword" onclick="fillKeyword('Samsung')">Samsung</span>
                <span class="example-keyword" onclick="fillKeyword('Greencom')">Greencom</span>
                <span class="example-keyword" onclick="fillKeyword('AI')">AI</span>
                <span class="example-keyword" onclick="fillKeyword('Crypto')">Crypto</span>
            </div>
        </div>
    </div>

    <script>
        function fillKeyword(keyword) {
            document.getElementById('keywordInput').value = keyword;
        }

        document.getElementById('analysisForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const keyword = document.getElementById('keywordInput').value.trim();
            if (!keyword) {
                showError('Please enter a keyword');
                return;
            }

            const analyzeBtn = document.getElementById('analyzeBtn');
            const loading = document.getElementById('loading');
            const error = document.getElementById('error');
            const success = document.getElementById('success');

            // Hide previous messages
            error.style.display = 'none';
            success.style.display = 'none';

            // Show loading state
            analyzeBtn.disabled = true;
            loading.style.display = 'block';

            try {
                const response = await fetch('/analyze-news', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ keyword: keyword })
                });

                const data = await response.json();

                if (response.ok) {
                    // Create success message with proper structure
                    const successMessage = document.createElement('div');
                    successMessage.className = 'success-message';
                    successMessage.textContent = `Analysis completed for '${keyword}'! Analyzed ${data.total_articles} news articles.`;
                    
                    // Create dashboard link
                    const dashboardLink = document.createElement('a');
                    dashboardLink.href = `/news-dashboard/${keyword}`;
                    dashboardLink.className = 'dashboard-link';
                    dashboardLink.textContent = `View ${keyword} News Dashboard`;
                    dashboardLink.target = '_blank';
                    
                    // Clear and populate success container
                    success.innerHTML = '';
                    success.appendChild(successMessage);
                    success.appendChild(dashboardLink);
                    success.style.display = 'block';
                } else {
                    showError(data.error || 'Analysis failed. Please try again.');
                }
            } catch (err) {
                showError('Network error. Please check your connection and try again.');
            } finally {
                analyzeBtn.disabled = false;
                loading.style.display = 'none';
            }
        });

        function showError(message) {
            const error = document.getElementById('error');
            error.textContent = message;
            error.style.display = 'block';
        }

        function showSuccess(message) {
            const success = document.getElementById('success');
            success.textContent = message;
            success.style.display = 'block';
        }
    </script>
</body>
</html>
    ''')

@app.route('/analyze-news', methods=['POST'])
def analyze_news():
    """Analyze sentiment for a given keyword using Google News"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({'error': 'Keyword is required'}), 400
        
        print(f"Starting Google News analysis for keyword: {keyword}")
        
        # Create analyzer
        analyzer = GoogleNewsSentimentAnalyzer(keyword)
        
        # Run analysis with 10 articles limit
        result = analyzer.run_analysis(limit=10, save_results=True)
        
        if not result:
            return jsonify({'error': 'No news articles found for this keyword'}), 404
        
        # Handle different return values from run_analysis
        if len(result) == 3:
            topic_scores, csv_filename, json_filename = result
        elif len(result) == 1:
            topic_scores = result
            csv_filename, json_filename = None, None
        else:
            return jsonify({'error': 'Unexpected analysis result format'}), 500
        
        # Calculate overall sentiment
        total_weight = sum(data['count'] for data in topic_scores.values())
        weighted_sum = sum(data['mean'] * data['count'] for data in topic_scores.values())
        overall_sentiment = weighted_sum / total_weight if total_weight > 0 else 0
        
        return jsonify({
            'success': True,
            'keyword': keyword,
            'total_articles': len(analyzer.collected_articles),
            'overall_sentiment': overall_sentiment,
            'topic_count': len(topic_scores),
            'csv_file': csv_filename,
            'json_file': json_filename
        })
        
    except Exception as e:
        print(f"Error in news analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/news-dashboard/<keyword>')
def serve_news_dashboard(keyword):
    """Serve the generated news dashboard for a keyword"""
    try:
        # Find the most recent files for this keyword
        keyword_lower = keyword.lower()
        
        # Look for CSV files
        csv_files = [f for f in os.listdir('.') if f.startswith(f"{keyword_lower}_news_sentiment_data_") and f.endswith('.csv')]
        json_files = [f for f in os.listdir('.') if f.startswith(f"{keyword_lower}_news_sentiment_scores_") and f.endswith('.json')]
        
        if not csv_files or not json_files:
            return f"<h1>News Dashboard not found for '{keyword}'</h1><p>Please run the analysis first.</p>", 404
        
        # Get the most recent files
        csv_file = sorted(csv_files)[-1]
        json_file = sorted(json_files)[-1]
        
        # Generate news dashboard HTML
        dashboard_html = generate_news_dashboard_html(keyword, csv_file, json_file)
        
        return dashboard_html
        
    except Exception as e:
        return f"<h1>Error loading news dashboard</h1><p>{str(e)}</p>", 500

def generate_news_dashboard_html(keyword, csv_file, json_file):
    """Generate the news dashboard HTML for a keyword"""
    try:
        # Read data
        df = pd.read_csv(csv_file)
        with open(json_file, 'r') as f:
            sentiment_scores = json.load(f)
        
        # Get recent articles for display
        recent_articles = df.head(10).copy()
        
        # Calculate overall sentiment
        total_weight = sum(data['count'] for data in sentiment_scores.values())
        weighted_sum = sum(data['mean'] * data['count'] for data in sentiment_scores.values())
        overall_sentiment = weighted_sum / total_weight if total_weight > 0 else 0
        
        # Keyword-specific color scheme
        color_schemes = {
            'tesla': {'primary': '#00D4AA', 'secondary': '#00A8CC'},
            'apple': {'primary': '#007AFF', 'secondary': '#5856D6'},
            'microsoft': {'primary': '#00BCF2', 'secondary': '#0078D4'},
            'google': {'primary': '#4285F4', 'secondary': '#34A853'},
            'amazon': {'primary': '#FF9900', 'secondary': '#146EB4'},
            'meta': {'primary': '#1877F2', 'secondary': '#42A5F5'},
            'netflix': {'primary': '#E50914', 'secondary': '#B81D13'},
            'nvidia': {'primary': '#76B900', 'secondary': '#5A9F00'},
            'samsung': {'primary': '#1428A0', 'secondary': '#1E3A8A'},
            'sony': {'primary': '#003791', 'secondary': '#004F9F'},
            'greencom': {'primary': '#00D4AA', 'secondary': '#00A8CC'},
            'ai': {'primary': '#667eea', 'secondary': '#764ba2'},
            'crypto': {'primary': '#FFD700', 'secondary': '#FFA500'}
        }
        
        keyword_lower = keyword.lower()
        colors = color_schemes.get(keyword_lower, {'primary': '#667eea', 'secondary': '#764ba2'})
        
        # Generate HTML (this would be a very long string, so I'll create it in a separate function)
        return create_news_dashboard_html(keyword, overall_sentiment, sentiment_scores, recent_articles, df, colors)
        
    except Exception as e:
        return f"<h1>Error generating news dashboard</h1><p>{str(e)}</p>"

def create_news_dashboard_html(keyword, overall_sentiment, sentiment_scores, recent_articles, df, colors):
    """Create the complete news dashboard HTML"""
    from news_dashboard_generator import generate_complete_news_dashboard_html
    return generate_complete_news_dashboard_html(keyword, overall_sentiment, sentiment_scores, recent_articles, df, colors)

if __name__ == '__main__':
    import os
    print("Starting Universal Sentiment Analysis API...")
    print("Reddit Analyzer: http://localhost:5000")
    print("Google News Analyzer: http://localhost:5000/news")
    
    # Get port from environment variable (for deployment) or use 5000 for local
    port = int(os.environ.get('PORT', 5000))
    # Disable debug mode in production (when PORT is set by hosting provider)
    debug_mode = os.environ.get('PORT') is None
    
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
