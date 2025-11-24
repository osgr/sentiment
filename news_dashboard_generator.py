#!/usr/bin/env python3
"""
News Dashboard Generator - Creates comprehensive dashboards for Google News sentiment analysis
"""

def generate_complete_news_dashboard_html(keyword, overall_sentiment, sentiment_scores, recent_articles, df, colors):
    """Generate a complete news dashboard HTML with all sections"""
    
    # Convert sentiment scores to JavaScript format for charts
    topic_labels = list(sentiment_scores.keys())
    topic_counts = [sentiment_scores[topic]['count'] for topic in topic_labels]
    topic_means = [sentiment_scores[topic]['mean'] for topic in topic_labels]
    topic_positives = [sentiment_scores[topic]['positive_ratio'] for topic in topic_labels]
    topic_negatives = [sentiment_scores[topic]['negative_ratio'] for topic in topic_labels]
    topic_neutrals = [sentiment_scores[topic]['neutral_ratio'] for topic in topic_labels]
    
    # Convert recent articles to JavaScript format
    recent_articles_js = []
    for _, article in recent_articles.iterrows():
        # Get topics for this article and ensure it's a proper list
        article_topics = article.get('topics', [])
        
        # Handle case where topics might be stored as a string representation of a list
        if isinstance(article_topics, str):
            try:
                # Try to evaluate the string as a Python list
                import ast
                article_topics = ast.literal_eval(article_topics)
            except:
                # If that fails, treat it as a single topic
                article_topics = [article_topics] if article_topics else []
        
        # Ensure it's a list
        if not isinstance(article_topics, list):
            article_topics = [article_topics] if article_topics else []
        
        # If no topics, use "Undefined topic"
        if not article_topics:
            article_topics = ['Undefined topic']
        
        recent_articles_js.append({
            'title': article['title'],
            'summary': article['summary'][:150] + '...' if len(article['summary']) > 150 else article['summary'],
            'link': article['link'],
            'source': article['source_name'],
            'sentiment': float(article['sentiment_combined']),
            'published': article['published'],
            'topics': article_topics
        })
    
    # Determine sentiment status
    sentiment_status = "positive" if overall_sentiment > 60 else "negative" if overall_sentiment < 40 else "neutral"
    sentiment_label = "Positive" if overall_sentiment > 60 else "Negative" if overall_sentiment < 40 else "Neutral"
    
    return f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{keyword} News Sentiment Dashboard</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}

            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, {colors["primary"]} 0%, {colors["secondary"]} 100%);
                min-height: 100vh;
                padding: 20px;
            }}

            .container {{
                max-width: 1400px;
                margin: 0 auto;
            }}

            .header {{
                background: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                padding: 30px;
                text-align: center;
                margin-bottom: 30px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
            }}

            .header h1 {{
                color: #333;
                font-size: 2.5rem;
                margin-bottom: 10px;
                font-weight: 700;
            }}

            .header p {{
                color: #666;
                font-size: 1.2rem;
                margin-bottom: 20px;
            }}

            .back-link {{
                display: inline-block;
                background: rgba(255, 255, 255, 0.2);
                color: white;
                padding: 10px 20px;
                border-radius: 20px;
                text-decoration: none;
                font-weight: 600;
                margin-bottom: 20px;
                transition: all 0.3s ease;
            }}

            .back-link:hover {{
                background: rgba(255, 255, 255, 0.3);
                transform: translateY(-2px);
            }}

            .dashboard-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                gap: 25px;
                margin-bottom: 30px;
            }}

            .card {{
                background: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                padding: 25px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                transition: transform 0.3s ease;
            }}

            .card:hover {{
                transform: translateY(-5px);
            }}

            .card h3 {{
                color: #333;
                font-size: 1.3rem;
                margin-bottom: 20px;
                text-align: center;
                font-weight: 600;
            }}

            .overall-sentiment {{
                text-align: center;
                background: linear-gradient(135deg, {colors["primary"]} 0%, {colors["secondary"]} 100%);
                color: white;
            }}

            .overall-sentiment h3 {{
                color: white;
            }}

            .sentiment-score {{
                font-size: 3rem;
                font-weight: 700;
                margin: 20px 0;
            }}

            .sentiment-status {{
                display: inline-block;
                padding: 8px 20px;
                border-radius: 20px;
                font-weight: 600;
                font-size: 1.1rem;
            }}

            .sentiment-status.positive {{
                background: rgba(76, 175, 80, 0.2);
                color: #4CAF50;
                border: 2px solid #4CAF50;
            }}

            .sentiment-status.negative {{
                background: rgba(244, 67, 54, 0.2);
                color: #F44336;
                border: 2px solid #F44336;
            }}

            .sentiment-status.neutral {{
                background: rgba(255, 152, 0, 0.2);
                color: #FF9800;
                border: 2px solid #FF9800;
            }}

            .chart-container {{
                position: relative;
                height: 300px;
                margin-top: 20px;
            }}

            .topic-analysis {{
                grid-column: 1 / -1;
            }}

            .topic-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-top: 20px;
            }}

            .topic-item {{
                background: #f8f9fa;
                padding: 15px;
                border-radius: 10px;
                border-left: 4px solid {colors["primary"]};
            }}

            .topic-name {{
                font-weight: 600;
                color: #333;
                margin-bottom: 8px;
            }}

            .topic-stats {{
                display: flex;
                justify-content: space-between;
                font-size: 0.9rem;
                color: #666;
            }}

            .recent-articles {{
                grid-column: 1 / -1;
            }}

            .article-item {{
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 15px;
                border-left: 4px solid {colors["primary"]};
                transition: transform 0.2s ease;
            }}

            .article-item:hover {{
                transform: translateX(5px);
            }}

            .article-header {{
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                margin-bottom: 10px;
            }}

            .article-title {{
                font-weight: 600;
                color: #333;
                margin-bottom: 5px;
                flex: 1;
                margin-right: 15px;
            }}

            .article-title a {{
                color: #333;
                text-decoration: none;
            }}

            .article-title a:hover {{
                color: {colors["primary"]};
            }}

            .article-source {{
                background: {colors["primary"]};
                color: white;
                padding: 4px 12px;
                border-radius: 15px;
                font-size: 0.8rem;
                font-weight: 600;
            }}

            .article-summary {{
                color: #666;
                margin-bottom: 10px;
                line-height: 1.5;
            }}

            .article-footer {{
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}

            .article-topics {{
                color: #555;
                margin-bottom: 10px;
                font-size: 0.9rem;
                padding: 5px 10px;
                background: rgba(102, 126, 234, 0.1);
                border-radius: 8px;
                border-left: 3px solid {colors["primary"]};
            }}

            .article-sentiment {{
                font-weight: 600;
            }}

            .article-sentiment.positive {{
                color: #4CAF50;
            }}

            .article-sentiment.negative {{
                color: #F44336;
            }}

            .article-sentiment.neutral {{
                color: #FF9800;
            }}

            .article-date {{
                color: #999;
                font-size: 0.9rem;
            }}

            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}

            .stat-card {{
                background: rgba(255, 255, 255, 0.95);
                border-radius: 15px;
                padding: 20px;
                text-align: center;
                box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
            }}

            .stat-number {{
                font-size: 2.5rem;
                font-weight: 700;
                color: {colors["primary"]};
                margin-bottom: 5px;
            }}

            .stat-label {{
                color: #666;
                font-weight: 600;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <a href="/news" class="back-link">← Back to News Analyzer</a>
            
            <div class="header">
                <h1>{keyword} News Sentiment Dashboard</h1>
                <p>Analysis based on latest Google News articles</p>
            </div>

            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">{len(df)}</div>
                    <div class="stat-label">Total Articles</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{len(sentiment_scores)}</div>
                    <div class="stat-label">Topics Analyzed</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{max(sentiment_scores.items(), key=lambda x: x[1]['count'])[0] if sentiment_scores else 'N/A'}</div>
                    <div class="stat-label">Top Topic</div>
                </div>
            </div>

            <div class="dashboard-grid">
                <!-- Overall Sentiment Score -->
                <div class="card overall-sentiment">
                    <h3>Overall Sentiment Score</h3>
                    <div class="sentiment-score">{overall_sentiment:.1f}%</div>
                    <div class="sentiment-status {sentiment_status}">{sentiment_label}</div>
                    <p style="margin-top: 15px; opacity: 0.9;">Based on {len(df)} news articles</p>
                </div>

                <!-- Sentiment Distribution -->
                <div class="card">
                    <h3>Sentiment Distribution</h3>
                    <div class="chart-container">
                        <canvas id="sentimentChart"></canvas>
                    </div>
                </div>

                <!-- Topic Analysis -->
                <div class="card">
                    <h3>Topic Analysis</h3>
                    <div class="chart-container">
                        <canvas id="topicChart"></canvas>
                    </div>
                </div>

                <!-- Sentiment by Topic -->
                <div class="card">
                    <h3>Sentiment Score by Topic</h3>
                    <div class="chart-container">
                        <canvas id="sentimentByTopicChart"></canvas>
                    </div>
                </div>

                <!-- Sentiment by Month -->
                <div class="card">
                    <h3>Sentiment Score by Month</h3>
                    <div class="chart-container">
                        <canvas id="sentimentByMonthChart"></canvas>
                    </div>
                </div>

                <!-- Topic Details -->
                <div class="card topic-analysis">
                    <h3>Topic Breakdown</h3>
                    <div class="topic-grid">
                        {"".join([f'''
                        <div class="topic-item">
                            <div class="topic-name">{topic}</div>
                            <div class="topic-stats">
                                <span>Articles: {data['count']}</span>
                                <span>Sentiment: {data['mean']:.1f}%</span>
                            </div>
                        </div>
                        ''' for topic, data in sentiment_scores.items()])}
                    </div>
                </div>

                <!-- Recent Articles -->
                <div class="card recent-articles">
                    <h3>Recent Articles</h3>
                    {"".join([f'''
                    <div class="article-item">
                        <div class="article-header">
                            <div class="article-title">
                                <a href="{article['link']}" target="_blank">{article['title']}</a>
                            </div>
                            <div class="article-source">{article['source']}</div>
                        </div>
                        <div class="article-summary">{article['summary']}</div>
                        <div class="article-topics">
                            <strong>Topics:</strong> {', '.join(article['topics']) if article['topics'] else 'Undefined topic'}
                        </div>
                        <div class="article-footer">
                            <div class="article-sentiment {'positive' if article['sentiment'] > 60 else 'negative' if article['sentiment'] < 40 else 'neutral'}">
                                Sentiment: {article['sentiment']:.1f}%
                            </div>
                            <div class="article-date">{article['published']}</div>
                        </div>
                    </div>
                    ''' for article in recent_articles_js])}
                </div>
            </div>
        </div>

        <script>
            // Data for charts
            const topicLabels = {topic_labels};
            const topicCounts = {topic_counts};
            const topicMeans = {topic_means};
            const topicPositives = {topic_positives};
            const topicNegatives = {topic_negatives};
            const topicNeutrals = {topic_neutrals};

            // Initialize charts after page load
            setTimeout(() => {{
                initializeDashboard();
            }}, 1000);

            function initializeDashboard() {{
                createSentimentChart();
                createTopicChart();
                createSentimentByTopicChart();
                createSentimentByMonthChart();
                updateOverallSentiment();
            }}

            function createSentimentChart() {{
                const ctx = document.getElementById('sentimentChart').getContext('2d');
                
                // Calculate overall sentiment distribution
                const positiveCount = topicPositives.reduce((sum, val, i) => sum + (val * topicCounts[i]), 0);
                const negativeCount = topicNegatives.reduce((sum, val, i) => sum + (val * topicCounts[i]), 0);
                const neutralCount = topicNeutrals.reduce((sum, val, i) => sum + (val * topicCounts[i]), 0);
                
                new Chart(ctx, {{
                    type: 'doughnut',
                    data: {{
                        labels: ['Positive', 'Neutral', 'Negative'],
                        datasets: [{{
                            data: [positiveCount, neutralCount, negativeCount],
                            backgroundColor: [
                                '#4CAF50',
                                '#FF9800', 
                                '#F44336'
                            ],
                            borderWidth: 0,
                            hoverOffset: 10
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                position: 'bottom',
                                labels: {{
                                    padding: 20,
                                    font: {{
                                        size: 14,
                                        weight: '600'
                                    }}
                                }}
                            }}
                        }}
                    }}
                }});
            }}

            function createTopicChart() {{
                const ctx = document.getElementById('topicChart').getContext('2d');
                
                new Chart(ctx, {{
                    type: 'bar',
                    data: {{
                        labels: topicLabels,
                        datasets: [{{
                            label: 'Number of Articles',
                            data: topicCounts,
                            backgroundColor: '{colors["primary"]}',
                            borderColor: '{colors["secondary"]}',
                            borderWidth: 2,
                            borderRadius: 8,
                            borderSkipped: false,
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                display: false
                            }}
                        }},
                        scales: {{
                            y: {{
                                beginAtZero: true,
                                min: 0,
                                grid: {{
                                    color: 'rgba(0,0,0,0.1)'
                                }},
                                ticks: {{
                                    stepSize: 1,
                                    font: {{
                                        size: 12,
                                        weight: '600'
                                    }}
                                }}
                            }},
                            x: {{
                                ticks: {{
                                    font: {{
                                        size: 11,
                                        weight: '600'
                                    }},
                                    maxRotation: 45
                                }}
                            }}
                        }}
                    }}
                }});
            }}

            function createSentimentByTopicChart() {{
                const ctx = document.getElementById('sentimentByTopicChart').getContext('2d');
                
                new Chart(ctx, {{
                    type: 'bar',
                    data: {{
                        labels: topicLabels,
                        datasets: [{{
                            label: 'Sentiment Score (%)',
                            data: topicMeans,
                            backgroundColor: '{colors["primary"]}',
                            borderColor: '{colors["secondary"]}',
                            borderWidth: 2,
                            borderRadius: 8,
                            borderSkipped: false,
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                display: false
                            }}
                        }},
                        scales: {{
                            y: {{
                                beginAtZero: true,
                                min: 0,
                                max: 100,
                                grid: {{
                                    color: 'rgba(0,0,0,0.1)'
                                }},
                                ticks: {{
                                    callback: function(value) {{
                                        return value + '%';
                                    }},
                                    font: {{
                                        size: 12,
                                        weight: '600'
                                    }}
                                }}
                            }},
                            x: {{
                                ticks: {{
                                    font: {{
                                        size: 11,
                                        weight: '600'
                                    }},
                                    maxRotation: 45
                                }}
                            }}
                        }}
                    }}
                }});
            }}

            function createSentimentByMonthChart() {{
                const ctx = document.getElementById('sentimentByMonthChart').getContext('2d');
                
                // Calculate monthly sentiment data
                const monthlyData = {{}};
                const recentArticles = {recent_articles_js};
                
                recentArticles.forEach(article => {{
                    const date = new Date(article.published);
                    const monthKey = `${{date.getFullYear()}}-${{String(date.getMonth() + 1).padStart(2, '0')}}`;
                    
                    if (!monthlyData[monthKey]) {{
                        monthlyData[monthKey] = {{ sentiments: [], count: 0 }};
                    }}
                    
                    monthlyData[monthKey].sentiments.push(article.sentiment);
                    monthlyData[monthKey].count++;
                }});
                
                // Calculate average sentiment for each month
                const sortedMonths = Object.keys(monthlyData).sort();
                const monthLabels = sortedMonths.map(month => {{
                    const [year, monthNum] = month.split('-');
                    return `${{year}}-${{monthNum}}`;
                }});
                const monthSentiments = sortedMonths.map(month => {{
                    const sentiments = monthlyData[month].sentiments;
                    return sentiments.reduce((sum, s) => sum + s, 0) / sentiments.length;
                }});
                
                new Chart(ctx, {{
                    type: 'line',
                    data: {{
                        labels: monthLabels,
                        datasets: [{{
                            label: 'Average Sentiment (%)',
                            data: monthSentiments,
                            borderColor: '{colors["primary"]}',
                            backgroundColor: 'rgba(102, 126, 234, 0.1)',
                            borderWidth: 3,
                            fill: true,
                            tension: 0.4,
                            pointBackgroundColor: '{colors["primary"]}',
                            pointBorderColor: '{colors["secondary"]}',
                            pointBorderWidth: 2,
                            pointRadius: 6,
                            pointHoverRadius: 8
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                display: false
                            }}
                        }},
                        scales: {{
                            y: {{
                                beginAtZero: true,
                                min: 0,
                                max: 100,
                                grid: {{
                                    color: 'rgba(0,0,0,0.1)'
                                }},
                                ticks: {{
                                    callback: function(value) {{
                                        return value + '%';
                                    }},
                                    font: {{
                                        size: 12,
                                        weight: '600'
                                    }}
                                }}
                            }},
                            x: {{
                                ticks: {{
                                    font: {{
                                        size: 11,
                                        weight: '600'
                                    }}
                                }}
                            }}
                        }}
                    }}
                }});
            }}

            function updateOverallSentiment() {{
                // This function can be used to update sentiment in real-time if needed
                console.log('Overall sentiment updated:', {overall_sentiment});
            }}
        </script>
    </body>
    </html>
    '''
