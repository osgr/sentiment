#!/usr/bin/env python3
"""
Google News RSS Sentiment Analyzer
"""

import feedparser
import pandas as pd
import numpy as np
import json
import time
import re
from datetime import datetime
from collections import defaultdict
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import urllib.parse
import requests
from bs4 import BeautifulSoup

class GoogleNewsSentimentAnalyzer:
    def __init__(self, keyword):
        self.keyword = keyword.lower()
        self.collected_articles = []
        self.analyzer = SentimentIntensityAnalyzer()
        
        # Universal topics that apply to most keywords
        self.topics = {
            'Technology': ['technology', 'tech', 'innovation', 'software', 'hardware', 'digital', 'ai', 'artificial intelligence'],
            'Product Quality': ['quality', 'reliability', 'durability', 'performance', 'efficiency', 'effectiveness', 'standard'],
            'Price': ['price', 'cost', 'expensive', 'affordable', 'value', 'worth', 'budget', 'cheap', 'overpriced', 'pricing'],
            'Design': ['design', 'style', 'look', 'appearance', 'aesthetic', 'beautiful', 'ugly', 'modern', 'elegant'],
            'Service': ['service', 'support', 'customer service', 'help', 'assistance', 'repair', 'maintenance', 'warranty'],
            'Innovation': ['innovation', 'innovative', 'breakthrough', 'revolutionary', 'cutting edge', 'advanced', 'pioneer'],
            'Brand': ['brand', 'image', 'reputation', 'perception', 'opinion', 'view', 'impression', 'company'],
            'User Experience': ['experience', 'usability', 'interface', 'easy', 'difficult', 'user friendly', 'intuitive']
        }
        
    def setup_news_api(self):
        """Setup for Google News RSS"""
        print(f"Setting up Google News RSS feed for '{self.keyword}'...")
        return True
    
    def clean_text(self, text):
        """Clean and preprocess text"""
        if not text or pd.isna(text):
            return ""
        
        # Remove URLs, mentions, and special characters
        text = re.sub(r'http\S+|www\S+|https\S+', '', str(text), flags=re.MULTILINE)
        text = re.sub(r'\@\w+|\#\w+', '', text)
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _convert_to_percentile(self, score):
        """Convert sentiment score from -0.2 to 0.2 range to 0-100% percentile"""
        # Clamp to -0.2 to 0.2 range first
        clamped_score = max(-0.2, min(0.2, score))
        # Convert to 0-100% range: (score + 0.2) / 0.4 * 100
        percentile = ((clamped_score + 0.2) / 0.4) * 100
        return round(percentile, 1)
    
    def analyze_sentiment(self, text):
        """Analyze sentiment using VADER and TextBlob"""
        if not text or len(text.strip()) < 3:
            return {'vader': 0.0, 'textblob': 0.0, 'combined': 0.0}
        
        # VADER sentiment
        vader_scores = self.analyzer.polarity_scores(text)
        vader_sentiment = vader_scores['compound']
        
        # TextBlob sentiment
        blob = TextBlob(text)
        textblob_sentiment = blob.sentiment.polarity
        
        # Combined score (weighted average)
        combined_sentiment = (vader_sentiment * 0.6) + (textblob_sentiment * 0.4)
        
        # Convert to percentile scores (0-100%)
        vader_percentile = self._convert_to_percentile(vader_sentiment)
        textblob_percentile = self._convert_to_percentile(textblob_sentiment)
        combined_percentile = self._convert_to_percentile(combined_sentiment)
        
        return {
            'vader': vader_percentile,
            'textblob': textblob_percentile,
            'combined': combined_percentile
        }
    
    def classify_topic(self, text):
        """Classify text into topics - returns only the first matching topic"""
        if not text:
            return []
        
        text_lower = text.lower()
        
        # Check each topic and return the first one that matches
        for topic, keywords in self.topics.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return [topic]  # Return only the first matching topic
        
        return []  # No topics matched
    
    def scrape_google_news(self, limit=10):
        """Scrape Google News RSS for the keyword"""
        print(f"Scraping Google News for '{self.keyword}' (limit: {limit} articles)...")
        
        try:
            # Create Google News RSS URL
            encoded_keyword = urllib.parse.quote(self.keyword)
            rss_url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=en-US&gl=US&ceid=US:en"
            
            print(f"Fetching RSS feed: {rss_url}")
            
            # Parse RSS feed
            feed = feedparser.parse(rss_url)
            
            if not feed.entries:
                print(f"No articles found for '{self.keyword}'")
                return
            
            print(f"Found {len(feed.entries)} articles in RSS feed")
            
            # Process articles (limit to specified number)
            articles_processed = 0
            for entry in feed.entries:
                if articles_processed >= limit:
                    break
                
                try:
                    # Extract article data
                    article_data = {
                        'id': entry.get('id', f"news_{articles_processed}"),
                        'type': 'news_article',
                        'source': 'google_news',
                        'title': entry.get('title', ''),
                        'summary': entry.get('summary', ''),
                        'link': entry.get('link', ''),
                        'published': entry.get('published', ''),
                        'published_parsed': entry.get('published_parsed', None),
                        'author': entry.get('author', ''),
                        'source_name': self._extract_source_name(entry.get('link', ''))
                    }
                    
                    # Create full text for analysis
                    full_text = f"{article_data['title']} {article_data['summary']}"
                    article_data['full_text'] = full_text
                    
                    # Convert published date to timestamp
                    if article_data['published_parsed']:
                        article_data['created_utc'] = time.mktime(article_data['published_parsed'])
                    else:
                        article_data['created_utc'] = time.time()
                    
                    # Check if article is relevant to keyword
                    if self._is_relevant_article(article_data):
                        self.collected_articles.append(article_data)
                        articles_processed += 1
                        print(f"Processed article {articles_processed}: {article_data['title'][:50]}...")
                    
                    # Small delay to be respectful
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"Error processing article: {e}")
                    continue
            
            print(f"Successfully collected {len(self.collected_articles)} relevant articles for '{self.keyword}'")
            
        except Exception as e:
            print(f"Error scraping Google News: {e}")
    
    def _extract_source_name(self, url):
        """Extract source name from URL"""
        try:
            if not url:
                return "Unknown"
            
            # Extract domain name
            domain = urllib.parse.urlparse(url).netloc
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Remove common suffixes
            domain = domain.split('.')[0]
            
            return domain.title()
        except:
            return "Unknown"
    
    def _is_relevant_article(self, article):
        """Check if article is relevant to the keyword"""
        text_to_check = article['full_text'].lower()
        keyword_lower = self.keyword.lower()
        
        # Check for exact keyword match or partial match
        if keyword_lower in text_to_check:
            return True
        
        # For generic terms, also check for word boundaries
        import re
        if re.search(r'\b' + re.escape(keyword_lower) + r'\b', text_to_check):
            return True
        
        return False
    
    def process_data(self):
        """Process collected articles and calculate sentiment scores"""
        print(f"Processing {len(self.collected_articles)} articles for '{self.keyword}'...")
        
        processed_articles = []
        
        for article in self.collected_articles:
            # Clean text
            full_text = self.clean_text(article['full_text'])
            
            # Analyze sentiment
            sentiment_scores = self.analyze_sentiment(full_text)
            
            # Classify topics
            topics = self.classify_topic(full_text)
            
            # Create processed article
            processed_article = {
                'id': article['id'],
                'type': article['type'],
                'source': article['source'],
                'source_name': article['source_name'],
                'title': article['title'],
                'summary': article['summary'],
                'full_text': full_text,
                'link': article['link'],
                'published': article['published'],
                'created_utc': article['created_utc'],
                'topics': topics,
                'sentiment_vader': sentiment_scores['vader'],
                'sentiment_textblob': sentiment_scores['textblob'],
                'sentiment_combined': sentiment_scores['combined'],
                'author': article['author']
            }
            
            processed_articles.append(processed_article)
        
        self.collected_articles = processed_articles
        print(f"Processed {len(self.collected_articles)} articles for '{self.keyword}'")
    
    def calculate_topic_sentiment_scores(self):
        """Calculate sentiment scores by topic"""
        print(f"Calculating sentiment scores by topic for '{self.keyword}'...")
        
        topic_data = defaultdict(list)
        
        # Group data by topic
        for article in self.collected_articles:
            if article['topics']:  # If article has topics
                for topic in article['topics']:
                    topic_data[topic].append(article['sentiment_combined'])
            else:  # If article has no topics, add to "Undefined topic"
                topic_data['Undefined topic'].append(article['sentiment_combined'])
        
        # Calculate statistics for each topic
        topic_scores = {}
        for topic, sentiments in topic_data.items():
            if sentiments:
                topic_scores[topic] = {
                    'count': len(sentiments),
                    'mean': np.mean(sentiments),
                    'median': np.median(sentiments),
                    'std': np.std(sentiments),
                    'min': np.min(sentiments),
                    'max': np.max(sentiments),
                    'positive_ratio': len([s for s in sentiments if s > 60]) / len(sentiments),
                    'negative_ratio': len([s for s in sentiments if s < 40]) / len(sentiments),
                    'neutral_ratio': len([s for s in sentiments if 40 <= s <= 60]) / len(sentiments)
                }
        
        # Sort topics to ensure "Undefined topic" appears last
        sorted_topics = {}
        undefined_topic = None
        
        for topic, data in topic_scores.items():
            if topic == 'Undefined topic':
                undefined_topic = data
            else:
                sorted_topics[topic] = data
        
        # Add "Undefined topic" at the end if it exists
        if undefined_topic:
            sorted_topics['Undefined topic'] = undefined_topic
        
        return sorted_topics
    
    def save_data(self, filename_prefix=None):
        """Save collected articles and sentiment scores"""
        if filename_prefix is None:
            filename_prefix = f"{self.keyword}_news_sentiment"
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save raw data
        if self.collected_articles:
            df = pd.DataFrame(self.collected_articles)
            csv_filename = f"{filename_prefix}_data_{timestamp}.csv"
            df.to_csv(csv_filename, index=False, encoding='utf-8')
            print(f"Articles data saved to: {csv_filename}")
        
        # Save topic scores
        topic_scores = self.calculate_topic_sentiment_scores()
        json_filename = f"{filename_prefix}_scores_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(topic_scores, f, indent=2, default=str)
        print(f"Sentiment scores saved to: {json_filename}")
        
        return csv_filename, json_filename, topic_scores
    
    def generate_report(self, topic_scores):
        """Generate a comprehensive sentiment analysis report"""
        print("\n" + "="*80)
        print(f"'{self.keyword.upper()}' GOOGLE NEWS SENTIMENT ANALYSIS REPORT")
        print("="*80)
        
        total_articles = len(self.collected_articles)
        sources = len(set(article['source_name'] for article in self.collected_articles))
        
        print(f"\nOVERALL STATISTICS:")
        print(f"   Keyword: {self.keyword.title()}")
        print(f"   Total Articles Analyzed: {total_articles}")
        print(f"   News Sources Covered: {sources}")
        
        if topic_scores:
            print(f"\nSENTIMENT SCORES BY TOPIC:")
            print("-" * 80)
            print(f"{'Topic':<15} {'Count':<8} {'Mean':<10} {'Positive%':<12} {'Negative%':<12} {'Neutral%':<10}")
            print("-" * 80)
            
            # Sort topics by count
            sorted_topics = sorted(topic_scores.items(), key=lambda x: x[1]['count'], reverse=True)
            
            for topic, data in sorted_topics:
                print(f"{topic:<15} {data['count']:<8} {data['mean']:<10.3f} {data['positive_ratio']*100:<11.1f}% {data['negative_ratio']*100:<11.1f}% {data['neutral_ratio']*100:<9.1f}%")
            
            # Top performing topics
            print(f"\nTOP PERFORMING TOPICS (by sentiment):")
            top_sentiment = sorted(topic_scores.items(), key=lambda x: x[1]['mean'], reverse=True)[:3]
            for i, (topic, data) in enumerate(top_sentiment, 1):
                sentiment_label = "Positive" if data['mean'] > 0.1 else "Negative" if data['mean'] < -0.1 else "Neutral"
                print(f"   {i}. {topic}: {data['mean']:.3f} ({sentiment_label})")
            
            # Most discussed topics
            print(f"\nMOST DISCUSSED TOPICS:")
            most_discussed = sorted(topic_scores.items(), key=lambda x: x[1]['count'], reverse=True)[:5]
            for i, (topic, data) in enumerate(most_discussed, 1):
                print(f"   {i}. {topic}: {data['count']} mentions")
        
        print(f"\nINTERPRETATION GUIDE:")
        print(f"   Sentiment scores range from -0.2 (very negative) to +0.2 (very positive)")
        print(f"   Scores between -0.1 and 0.1 are considered neutral")
        print(f"   Positive ratio: percentage of positive mentions")
        print(f"   Negative ratio: percentage of negative mentions")
        print(f"   Neutral ratio: percentage of neutral mentions")
        print("="*80)
    
    def run_analysis(self, limit=10, save_results=True):
        """Run the complete Google News sentiment analysis"""
        print(f"Starting '{self.keyword}' Google News Sentiment Analysis...")
        print("="*60)
        print(f"Target: {limit} news articles for analysis")
        print("="*60)
        
        # Setup
        if not self.setup_news_api():
            return None
        
        # Scrape news
        self.scrape_google_news(limit)
        
        if not self.collected_articles:
            print(f"No news articles found for '{self.keyword}'. Exiting.")
            return None
        
        # Process data
        self.process_data()
        
        # Calculate scores
        topic_scores = self.calculate_topic_sentiment_scores()
        
        # Generate report
        self.generate_report(topic_scores)
        
        # Save results
        if save_results:
            csv_filename, json_filename, saved_topic_scores = self.save_data()
            print(f"\nAnalysis completed successfully!")
            print(f"Analyzed {len(self.collected_articles)} news articles for '{self.keyword}'")
            print(f"Generated sentiment scores for {len(topic_scores)} topics")
            return topic_scores, csv_filename, json_filename
        
        return topic_scores

if __name__ == "__main__":
    # Test the analyzer
    analyzer = GoogleNewsSentimentAnalyzer("Tesla")
    result = analyzer.run_analysis(limit=5, save_results=True)
