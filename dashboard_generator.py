#!/usr/bin/env python3
"""
Dashboard Generator for Universal Sentiment Analysis
"""

import pandas as pd
import json
from datetime import datetime

def generate_complete_dashboard_html(company, overall_sentiment, sentiment_scores, monthly_data, recent_posts, df, colors):
    """Generate a complete dashboard HTML with all features"""
    
    html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{company} Reddit Sentiment Analysis Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, {colors["primary"]} 0%, {colors["secondary"]} 100%);
            min-height: 100vh;
            color: #333;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}

        .header {{
            text-align: center;
            margin-bottom: 30px;
            color: white;
        }}

        .header h1 {{
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}

        .header p {{
            font-size: 1.2rem;
            opacity: 0.9;
        }}

        .back-btn {{
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(255,255,255,0.2);
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 25px;
            cursor: pointer;
            text-decoration: none;
            font-weight: bold;
            transition: all 0.3s ease;
        }}

        .back-btn:hover {{
            background: rgba(255,255,255,0.3);
            transform: translateY(-2px);
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }}

        .stat-card:hover {{
            transform: translateY(-5px);
        }}

        .stat-number {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 10px;
        }}

        .stat-label {{
            font-size: 1rem;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .positive {{ color: #34C759; }}
        .negative {{ color: #FF3B30; }}
        .neutral {{ color: #FF9500; }}

        .overall-sentiment {{
            border: 3px solid #34C759;
            background: linear-gradient(135deg, #f8fff8 0%, #e8f5e8 100%);
        }}

        .sentiment-status {{
            font-size: 1rem;
            font-weight: bold;
            margin-top: 10px;
            padding: 5px 15px;
            border-radius: 20px;
            background: #34C759;
            color: white;
            display: inline-block;
        }}

        .charts-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }}

        .chart-container {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            height: 400px;
            position: relative;
        }}

        .chart-title {{
            font-size: 1.3rem;
            font-weight: bold;
            margin-bottom: 20px;
            text-align: center;
            color: #333;
        }}

        .monthly-chart {{
            grid-column: 1 / -1;
        }}

        .topic-scores {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}

        .topic-scores h2 {{
            margin-bottom: 20px;
            text-align: center;
            color: #333;
        }}

        .sentiment-legend {{
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-bottom: 20px;
            font-size: 0.9rem;
        }}

        .legend-item {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}

        .topic-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
        }}

        .topic-card {{
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s ease;
        }}

        .topic-card:hover {{
            border-color: {colors["primary"]};
            transform: translateY(-2px);
        }}

        .topic-name {{
            font-size: 1.2rem;
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }}

        .topic-stats {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            font-size: 0.9rem;
        }}

        .topic-stat {{
            display: flex;
            justify-content: space-between;
        }}

        .sentiment-bar {{
            height: 12px;
            background: #e0e0e0;
            border-radius: 6px;
            margin: 10px 0;
            position: relative;
            overflow: visible;
        }}

        .sentiment-fill {{
            height: 100%;
            border-radius: 6px;
            transition: width 0.5s ease;
            position: absolute;
            top: 0;
            left: 0;
            background: linear-gradient(90deg, #FF3B30 0%, #FF9500 50%, #34C759 100%);
        }}

        .sentiment-marker {{
            position: absolute;
            top: -4px;
            width: 4px;
            height: 20px;
            background: #333;
            border-radius: 2px;
            transform: translateX(-50%);
            z-index: 10;
        }}

        .sentiment-scale {{
            display: flex;
            justify-content: space-between;
            font-size: 0.7rem;
            color: #666;
            margin-top: 5px;
        }}

        .recent-mentions {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}

        .recent-mentions h2 {{
            margin-bottom: 20px;
            text-align: center;
            color: #333;
        }}

        .mentions-list {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}

        .mention-link {{
            text-decoration: none;
            color: inherit;
            display: block;
        }}

        .mention-item {{
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s ease;
            cursor: pointer;
        }}

        .mention-item:hover {{
            border-color: {colors["primary"]};
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}

        .mention-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            flex-wrap: wrap;
            gap: 10px;
        }}

        .mention-type {{
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
            background: #E3F2FD;
            color: #1976D2;
        }}

        .mention-subreddit {{
            font-weight: bold;
            color: {colors["primary"]};
            font-size: 0.9rem;
        }}

        .mention-date {{
            font-size: 0.8rem;
            color: #666;
            font-weight: 500;
        }}

        .mention-sentiment {{
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: bold;
        }}

        .mention-sentiment.positive {{
            background: #E8F5E8;
            color: #2E7D32;
        }}

        .mention-sentiment.negative {{
            background: #FFEBEE;
            color: #C62828;
        }}

        .mention-sentiment.neutral {{
            background: #FFF3E0;
            color: #EF6C00;
        }}

        .mention-content {{
            margin-bottom: 15px;
        }}

        .mention-content strong {{
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-size: 1.1rem;
        }}

        .mention-content p {{
            color: #666;
            font-size: 0.95rem;
            line-height: 1.4;
        }}

        .footer {{
            text-align: center;
            margin-top: 40px;
            color: white;
            opacity: 0.8;
        }}

        @media (max-width: 768px) {{
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <a href="/" class="back-btn">← Back to Analyzer</a>
    
    <div class="container">
        <div class="header">
            <h1>{company} Reddit Sentiment Analysis</h1>
            <p>Comprehensive sentiment analysis across {len(sentiment_scores)} key topics</p>
        </div>

        <div class="stats-grid">
            <div class="stat-card overall-sentiment">
                <div class="stat-number">{overall_sentiment:.1f}%</div>
                <div class="stat-label">Overall Sentiment Score</div>
                <div class="sentiment-status {'positive' if overall_sentiment > 60 else 'negative' if overall_sentiment < 40 else 'neutral'}">{'Positive' if overall_sentiment > 60 else 'Negative' if overall_sentiment < 40 else 'Neutral'}</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(df)}</div>
                <div class="stat-label">Total Items Analyzed</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(df[df['type'] == 'post'])}</div>
                <div class="stat-label">Posts</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(df[df['type'] == 'comment'])}</div>
                <div class="stat-label">Comments</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{df['subreddit'].nunique()}</div>
                <div class="stat-label">Subreddits Covered</div>
            </div>
        </div>

        <div class="charts-grid">
            <div class="chart-container">
                <div class="chart-title">Sentiment Distribution by Topic</div>
                <canvas id="sentimentChart" width="400" height="300"></canvas>
            </div>
            <div class="chart-container">
                <div class="chart-title">Topic Discussion Volume</div>
                <canvas id="volumeChart" width="400" height="300"></canvas>
            </div>
        </div>

        <div class="charts-grid">
            <div class="chart-container monthly-chart">
                <div class="chart-title">Sentiment Trend by Month</div>
                <canvas id="monthlyChart" width="800" height="300"></canvas>
            </div>
        </div>

        <div class="charts-grid">
            <div class="chart-container" style="grid-column: 1 / -1;">
                <div class="chart-title">{company} Brand Radar</div>
                <canvas id="radarChart" width="800" height="300"></canvas>
            </div>
        </div>

        <div class="topic-scores">
            <h2>Detailed Topic Analysis</h2>
            <div class="sentiment-legend">
                <div class="legend-item">
                    <div class="legend-color" style="background: linear-gradient(90deg, #FF3B30 0%, #FF9500 50%, #34C759 100%); width: 100px; height: 12px; position: relative;">
                        <div style="position: absolute; left: 25%; top: 0; height: 100%; width: 1px; background: #999;"></div>
                        <div style="position: absolute; left: 50%; top: 0; height: 100%; width: 1px; background: #333;"></div>
                        <div style="position: absolute; left: 75%; top: 0; height: 100%; width: 1px; background: #999;"></div>
                    </div>
                    <span>Sentiment Score (0% to 100%)</span>
                </div>
            </div>
            <div class="topic-grid" id="topic-grid">
                <!-- Will be populated by JavaScript -->
            </div>
        </div>

        <div class="recent-mentions">
            <h2>5 Most Recent {company} Posts</h2>
            <div class="mentions-list">'''

    # Add recent mentions
    for _, row in recent_posts.iterrows():
        reddit_url = f"https://reddit.com/r/{row['subreddit']}/comments/{row['id']}/"
        date_str = datetime.fromtimestamp(row['created_utc']).strftime('%b %d, %Y')
        sentiment = row['sentiment_combined']
        sentiment_class = 'positive' if sentiment > 60 else 'negative' if sentiment < 40 else 'neutral'
        text_content = str(row['text']) if pd.notna(row['text']) and str(row['text']) != 'nan' else "No text content"
        
        html_content += f'''
                <a href="{reddit_url}" target="_blank" class="mention-link">
                    <div class="mention-item">
                        <div class="mention-header">
                            <span class="mention-type">Post</span>
                            <span class="mention-subreddit">r/{row['subreddit']}</span>
                            <span class="mention-date">{date_str}</span>
                            <span class="mention-sentiment {sentiment_class}">{sentiment:+.3f}</span>
                        </div>
                        <div class="mention-content">
                            <strong>{str(row['title'])}</strong>
                            <p>{text_content[:150]}{'...' if len(text_content) > 150 else ''}</p>
                        </div>
                    </div>
                </a>'''

    html_content += f'''
            </div>
        </div>

        <div class="footer">
            <p>Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
            <p>Sentiment scores range from 0% (very negative) to 100% (very positive)</p>
        </div>
    </div>

    <script>
        // Data from {company} analysis
        const topicsData = {json.dumps(sentiment_scores, indent=8)};
        const monthlyData = {json.dumps(monthly_data, indent=8)};

        // Wait for DOM and Chart.js to load
        document.addEventListener('DOMContentLoaded', function() {{
            console.log('DOM loaded, waiting for Chart.js...');
            
            setTimeout(() => {{
                if (typeof Chart === 'undefined') {{
                    console.error('Chart.js not available');
                    return;
                }}
                
                console.log('Chart.js loaded, creating charts...');
                
                createSentimentChart();
                createVolumeChart();
                createMonthlyChart();
                createRadarChart();
                populateTopicGrid();
                
                console.log('All charts created successfully');
            }}, 1000);
        }});

        function createSentimentChart() {{
            console.log('Creating sentiment chart...');
            
            const ctx = document.getElementById('sentimentChart').getContext('2d');
            const topics = Object.keys(topicsData);
            const sentiments = topics.map(topic => topicsData[topic].mean);
            const colors = sentiments.map(sentiment => {{
                if (sentiment > 60) return '#34C759';
                if (sentiment < 40) return '#FF3B30';
                return '#FF9500';
            }});

            new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: topics,
                    datasets: [{{
                        label: 'Sentiment Score',
                        data: sentiments,
                        backgroundColor: colors,
                        borderColor: colors,
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{
                            beginAtZero: false,
                            min: 0,
                            max: 100,
                            title: {{
                                display: true,
                                text: 'Sentiment Score (%)'
                            }}
                        }}
                    }},
                    plugins: {{
                        legend: {{
                            display: false
                        }}
                    }}
                }}
            }});
            
            console.log('Sentiment chart created');
        }}

        function createVolumeChart() {{
            console.log('Creating volume chart...');
            
            const ctx = document.getElementById('volumeChart').getContext('2d');
            const topics = Object.keys(topicsData);
            const counts = topics.map(topic => topicsData[topic].count);

            new Chart(ctx, {{
                type: 'doughnut',
                data: {{
                    labels: topics,
                    datasets: [{{
                        data: counts,
                        backgroundColor: [
                            '{colors["primary"]}', '{colors["secondary"]}', '#FF9500', '#34C759',
                            '#FF3B30', '#AF52DE', '#FF2D92', '#5AC8FA'
                        ]
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            position: 'bottom'
                        }}
                    }}
                }}
            }});
            
            console.log('Volume chart created');
        }}

        function createMonthlyChart() {{
            console.log('Creating monthly chart...');
            
            const ctx = document.getElementById('monthlyChart').getContext('2d');
            const sortedMonths = Object.keys(monthlyData).sort();
            const labels = sortedMonths.map(month => {{
                const [year, monthNum] = month.split('-');
                return `${{year}}-${{monthNum}}`;
            }});
            const sentiments = sortedMonths.map(month => monthlyData[month].mean);
            const counts = sortedMonths.map(month => monthlyData[month].count);

            new Chart(ctx, {{
                type: 'line',
                data: {{
                    labels: labels,
                    datasets: [{{
                        label: 'Average Sentiment Score',
                        data: sentiments,
                        borderColor: 'rgb({colors["primary"][1:]})',
                        backgroundColor: 'rgba({colors["primary"][1:]}, 0.2)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: 'rgb({colors["primary"][1:]})',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 4
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{
                            beginAtZero: false,
                            min: 0,
                            max: 100,
                            title: {{
                                display: true,
                                text: 'Sentiment Score (%)'
                            }}
                        }},
                        x: {{
                            title: {{
                                display: true,
                                text: 'Month'
                            }},
                            ticks: {{
                                maxRotation: 45
                            }}
                        }}
                    }},
                    plugins: {{
                        legend: {{
                            display: true,
                            position: 'top'
                        }},
                        tooltip: {{
                            callbacks: {{
                                afterLabel: function(context) {{
                                    const month = sortedMonths[context.dataIndex];
                                    return `Posts: ${{monthlyData[month].count}}`;
                                }}
                            }}
                        }}
                    }}
                }}
            }});
            
            console.log('Monthly chart created');
        }}

        function createRadarChart() {{
            console.log('Creating radar chart...');
            
            const ctx = document.getElementById('radarChart').getContext('2d');
            
            const topics = Object.keys(topicsData);
            const radarData = {{
                labels: topics,
                datasets: [{{
                    label: 'Sentiment',
                    data: topics.map(topic => topicsData[topic].mean),
                    backgroundColor: 'rgba({colors["primary"][1:]}, 0.3)',
                    borderColor: 'rgba({colors["primary"][1:]}, 1)',
                    borderWidth: 3,
                    pointBackgroundColor: 'rgba({colors["primary"][1:]}, 1)',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 3,
                    pointHoverBackgroundColor: 'rgba({colors["primary"][1:]}, 0.8)',
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 4,
                    pointHoverRadius: 8
                }}]
            }};

            new Chart(ctx, {{
                type: 'radar',
                data: radarData,
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        r: {{
                            beginAtZero: true,
                            min: 0,
                            max: 100,
                            ticks: {{
                                stepSize: 25,
                                callback: function(value) {{
                                    return value + '%';
                                }},
                                color: '#444',
                                font: {{
                                    size: 12,
                                    weight: 'bold'
                                }},
                                backdropColor: 'rgba(255, 255, 255, 0.8)',
                                backdropPadding: 4
                            }},
                            grid: {{
                                color: 'rgba(0, 0, 0, 0.2)',
                                lineWidth: 2
                            }},
                            angleLines: {{
                                color: 'rgba(0, 0, 0, 0.2)',
                                lineWidth: 2
                            }},
                            pointLabels: {{
                                color: '#222',
                                font: {{
                                    size: 14,
                                    weight: 'bold'
                                }},
                                padding: 15
                            }}
                        }}
                    }},
                    plugins: {{
                        legend: {{
                            display: true,
                            position: 'bottom',
                            labels: {{
                                usePointStyle: true,
                                padding: 20,
                                font: {{
                                    size: 14,
                                    weight: 'bold'
                                }}
                            }}
                        }},
                        tooltip: {{
                            enabled: true,
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#fff',
                            bodyColor: '#fff',
                            borderColor: '{colors["primary"]}',
                            borderWidth: 2,
                            cornerRadius: 8,
                            displayColors: true,
                            callbacks: {{
                                label: function(context) {{
                                    const topic = topics[context.dataIndex];
                                    return topic + ': ' + context.parsed.r.toFixed(1) + '%';
                                }}
                            }}
                        }}
                    }},
                    elements: {{
                        line: {{
                            borderWidth: 4,
                            tension: 0.2
                        }},
                        point: {{
                            radius: 6,
                            hoverRadius: 10
                        }}
                    }},
                    interaction: {{
                        intersect: false,
                        mode: 'point'
                    }},
                    animation: {{
                        duration: 2000,
                        easing: 'easeInOutQuart'
                    }},
                    onHover: function(event, elements) {{
                        event.native.target.style.cursor = elements.length > 0 ? 'pointer' : 'default';
                    }}
                }}
            }});
            
            console.log('Radar chart created');
        }}

        function populateTopicGrid() {{
            console.log('Populating topic grid...');
            
            const grid = document.getElementById('topic-grid');
            if (!grid) {{
                console.error('Topic grid not found');
                return;
            }}
            
            grid.innerHTML = '';

            Object.entries(topicsData).forEach(([topic, data]) => {{
                const card = document.createElement('div');
                card.className = 'topic-card';
                
                const sentimentClass = data.mean > 60 ? 'positive' : data.mean < 40 ? 'negative' : 'neutral';
                const sentimentLabel = data.mean > 60 ? 'Positive' : data.mean < 40 ? 'Negative' : 'Neutral';
                
                const sentimentPosition = data.mean;

                card.innerHTML = `
                    <div class="topic-name">${{topic}}</div>
                    <div class="sentiment-bar">
                        <div class="sentiment-fill" style="width: 100%;"></div>
                        <div class="sentiment-marker" style="left: ${{sentimentPosition}}%;"></div>
                    </div>
                    <div class="sentiment-scale">
                        <span>0%</span>
                        <span>50%</span>
                        <span>100%</span>
                    </div>
                    <div class="topic-stats">
                        <div class="topic-stat">
                            <span>Sentiment:</span>
                            <span class="${{sentimentClass}}">${{data.mean.toFixed(1)}}% (${{sentimentLabel}})</span>
                        </div>
                        <div class="topic-stat">
                            <span>Mentions:</span>
                            <span>${{data.count}}</span>
                        </div>
                        <div class="topic-stat">
                            <span>Positive:</span>
                            <span>${{(data.positive_ratio * 100).toFixed(1)}}%</span>
                        </div>
                        <div class="topic-stat">
                            <span>Negative:</span>
                            <span>${{(data.negative_ratio * 100).toFixed(1)}}%</span>
                        </div>
                    </div>
                `;
                
                grid.appendChild(card);
            }});
            
            console.log('Topic grid populated');
        }}
    </script>
</body>
</html>'''
    
    return html_content
