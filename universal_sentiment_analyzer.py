#!/usr/bin/env python3
"""
Universal Reddit Sentiment Analyzer for any company
"""

import praw
import pandas as pd
import numpy as np
import json
import time
import re
from datetime import datetime
from collections import defaultdict
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk

class UniversalSentimentAnalyzer:
    def __init__(self, keyword):
        self.keyword = keyword.lower()
        self.reddit = None
        self.collected_data = []
        self.analyzer = SentimentIntensityAnalyzer()
        
        # Universal topics that apply to most companies
        self.topics = {
            'Technology': ['technology', 'tech', 'innovation', 'software', 'hardware', 'digital', 'ai', 'artificial intelligence'],
            'Product Quality': ['quality', 'reliability', 'durability', 'performance', 'efficiency', 'effectiveness', 'standard'],
            'Price': ['price', 'cost', 'expensive', 'affordable', 'value', 'worth', 'budget', 'cheap', 'overpriced', 'pricing'],
            'Design': ['design', 'style', 'look', 'appearance', 'aesthetic', 'beautiful', 'ugly', 'modern', 'elegant'],
            'Service': ['service', 'support', 'customer service', 'help', 'assistance', 'repair', 'maintenance', 'warranty'],
            'Innovation': ['innovation', 'innovative', 'breakthrough', 'revolutionary', 'cutting edge', 'advanced', 'pioneer'],
            'Brand Image': ['brand', 'image', 'reputation', 'perception', 'opinion', 'view', 'impression', 'company'],
            'User Experience': ['experience', 'usability', 'interface', 'easy', 'difficult', 'user friendly', 'intuitive']
        }
        
        # Subreddits based on keyword
        self.subreddits = self._get_search_subreddits()
        
    def _get_search_subreddits(self):
        """Get relevant subreddits based on keyword - with fallback to broad search"""
        base_subreddits = ['stocks', 'investing', 'technology', 'business', 'finance']
        
        # Company/product-specific subreddit mapping
        keyword_subreddits = {
            'tesla': ['teslamotors', 'tesla', 'teslainvestorsclub', 'realtesla', 'electricvehicles', 'cars'],
            'apple': ['apple', 'iphone', 'ipad', 'mac', 'macbook', 'ios', 'macos', 'applewatch', 'airpods'],
            'microsoft': ['microsoft', 'windows', 'xbox', 'azure', 'office365', 'surface'],
            'google': ['google', 'android', 'pixel', 'chrome', 'youtube', 'search'],
            'amazon': ['amazon', 'aws', 'prime', 'kindle', 'echo', 'alexa'],
            'meta': ['facebook', 'meta', 'instagram', 'whatsapp', 'oculus', 'vr'],
            'netflix': ['netflix', 'streaming', 'movies', 'tv'],
            'nvidia': ['nvidia', 'gpu', 'graphics', 'ai', 'gaming'],
            'intel': ['intel', 'cpu', 'processor', 'computing'],
            'amd': ['amd', 'ryzen', 'radeon', 'processor'],
            'samsung': ['samsung', 'galaxy', 'android', 'smartphone'],
            'sony': ['sony', 'playstation', 'ps5', 'gaming', 'electronics'],
            'disney': ['disney', 'marvel', 'starwars', 'entertainment'],
            'uber': ['uber', 'rideshare', 'transportation'],
            'airbnb': ['airbnb', 'travel', 'accommodation'],
            'spotify': ['spotify', 'music', 'streaming'],
            'twitter': ['twitter', 'x', 'socialmedia'],
            'linkedin': ['linkedin', 'professional', 'networking'],
            'zoom': ['zoom', 'video', 'meeting', 'remote'],
            'slack': ['slack', 'workplace', 'communication'],
            'iphone': ['iphone', 'apple', 'ios', 'smartphone'],
            'android': ['android', 'google', 'pixel', 'smartphone'],
            'crypto': ['cryptocurrency', 'bitcoin', 'ethereum', 'crypto', 'cryptomarkets'],
            'ai': ['artificial', 'machinelearning', 'ai', 'technology'],
            'gaming': ['gaming', 'games', 'pcgaming', 'nintendo', 'playstation', 'xbox']
        }
        
        # Get keyword-specific subreddits
        specific_subreddits = keyword_subreddits.get(self.keyword, [])
        
        # For unknown keywords, use broader search approach
        if not specific_subreddits:
            # Use popular subreddits for broader coverage
            broad_subreddits = ['all', 'popular', 'technology', 'business', 'finance', 'investing', 'stocks', 'worldnews', 'news', 'askreddit']
            return broad_subreddits[:8]
        
        # Combine and remove duplicates
        all_subreddits = specific_subreddits + base_subreddits
        unique_subreddits = list(dict.fromkeys(all_subreddits))  # Preserve order, remove duplicates
        
        return unique_subreddits[:10]  # Limit to 10 subreddits to avoid rate limits
    
    def setup_reddit_api(self, client_id, client_secret, user_agent):
        """Setup Reddit API connection"""
        try:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
            # Test connection
            self.reddit.user.me()
            print(f"Reddit API connection established successfully for '{self.keyword}' keyword!")
            return True
        except Exception as e:
            print(f"Error connecting to Reddit API: {e}")
            return False
    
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
        """Classify text into topics"""
        if not text:
            return []
        
        text_lower = text.lower()
        classified_topics = []
        
        for topic, keywords in self.topics.items():
            for keyword in keywords:
                if keyword in text_lower:
                    classified_topics.append(topic)
                    break
        
        return classified_topics
    
    def scrape_reddit_data(self, limit_per_subreddit=100):
        """Scrape Reddit data from specified subreddits - focused on 2025 data"""
        print(f"Scraping 2025 Reddit data for '{self.keyword}' from {len(self.subreddits)} subreddits...")
        
        # 2025 timestamps
        start_2025 = datetime(2025, 1, 1).timestamp()
        end_2025 = datetime(2025, 12, 31).timestamp()
        
        # Check if we're using broad search (for unknown keywords)
        if 'all' in self.subreddits:
            print("Using broad search strategy for unknown keyword...")
            return self._search_all_reddit(limit_per_subreddit, start_2025, end_2025)
        
        for subreddit_name in self.subreddits:
            print(f"Scraping r/{subreddit_name} for 2025 data...")
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Search for keyword-related posts with multiple time filters
                search_query = self.keyword
                
                # Try different sorting methods to get more data
                posts_collected = set()  # Avoid duplicates
                
                # Method 1: Search by relevance
                try:
                    posts = list(subreddit.search(search_query, limit=limit_per_subreddit, sort='relevance'))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with relevance search in r/{subreddit_name}: {e}")
                
                # Method 2: Search by new posts
                try:
                    posts = list(subreddit.search(search_query, limit=limit_per_subreddit, sort='new'))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with new search in r/{subreddit_name}: {e}")
                
                # Method 3: Get hot posts from 2025
                try:
                    posts = list(subreddit.hot(limit=limit_per_subreddit))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with hot posts in r/{subreddit_name}: {e}")
                
                # Method 4: Get new posts from 2025
                try:
                    posts = list(subreddit.new(limit=limit_per_subreddit))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with new posts in r/{subreddit_name}: {e}")
                
                time.sleep(3)  # Increased rate limiting for more requests
                
            except Exception as e:
                print(f"Error scraping r/{subreddit_name}: {e}")
                continue
        
        print(f"Collected {len(self.collected_data)} posts and comments for '{self.keyword}' from 2025")
    
    def _search_all_reddit(self, limit_per_subreddit, start_2025, end_2025):
        """Search across all of Reddit for the keyword"""
        print("Searching across all of Reddit for keyword mentions...")
        
        # Popular subreddits to search
        popular_subreddits = ['popular', 'all', 'technology', 'business', 'finance', 'investing', 'stocks', 'worldnews', 'news', 'askreddit']
        
        for subreddit_name in popular_subreddits:
            print(f"Searching r/{subreddit_name} for '{self.keyword}'...")
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Search for keyword across all posts
                posts_collected = set()
                
                # Search by relevance
                try:
                    posts = list(subreddit.search(self.keyword, limit=limit_per_subreddit, sort='relevance'))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with relevance search in r/{subreddit_name}: {e}")
                
                # Search by new
                try:
                    posts = list(subreddit.search(self.keyword, limit=limit_per_subreddit, sort='new'))
                    for post in posts:
                        if post.id not in posts_collected and start_2025 <= post.created_utc <= end_2025:
                            posts_collected.add(post.id)
                            if self._is_relevant_post(post):
                                self._process_post(post, subreddit_name)
                except Exception as e:
                    print(f"Error with new search in r/{subreddit_name}: {e}")
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                print(f"Error searching r/{subreddit_name}: {e}")
                continue
        
        print(f"Collected {len(self.collected_data)} posts and comments for '{self.keyword}' from broad Reddit search")
    
    def _process_post(self, post, subreddit_name):
        """Process a single post and its comments"""
        # Process post
        post_data = {
            'id': post.id,
            'type': 'post',
            'subreddit': subreddit_name,
            'title': post.title,
            'text': post.selftext,
            'full_text': f"{post.title} {post.selftext}",
            'score': post.score,
            'upvote_ratio': post.upvote_ratio,
            'num_comments': post.num_comments,
            'created_utc': post.created_utc,
            'author': str(post.author) if post.author else 'deleted'
        }
        self.collected_data.append(post_data)
        
        # Get more comments for better monthly analysis
        try:
            post.comments.replace_more(limit=2)  # Allow more comment expansion
            comments = post.comments.list()[:25]  # Increased from 10 to 25 comments
            
            for comment in comments:
                if (hasattr(comment, 'body') and 
                    comment.body != '[deleted]' and 
                    comment.body != '[removed]' and
                    len(comment.body.strip()) > 10 and  # Filter out very short comments
                    self._is_relevant_comment(comment)):
                    
                    comment_data = {
                        'id': comment.id,
                        'type': 'comment',
                        'subreddit': subreddit_name,
                        'title': post.title,  # Use post title as context
                        'text': comment.body,
                        'full_text': f"{post.title} {comment.body}",
                        'score': comment.score,
                        'upvote_ratio': 1.0,
                        'num_comments': 0,
                        'created_utc': comment.created_utc,
                        'author': str(comment.author) if comment.author else 'deleted'
                    }
                    self.collected_data.append(comment_data)
        except Exception as e:
            print(f"Error processing comments for post {post.id}: {e}")
    
    def _is_relevant_post(self, post):
        """Check if post is relevant to the keyword"""
        text_to_check = f"{post.title} {post.selftext}".lower()
        
        # For generic keywords, be more flexible with matching
        if self.keyword in ['all', 'popular', 'technology']:
            return True  # Accept all posts for broad searches
        
        # Check for exact keyword match or partial match
        keyword_lower = self.keyword.lower()
        if keyword_lower in text_to_check:
            return True
        
        # For generic terms, also check for word boundaries
        import re
        if re.search(r'\b' + re.escape(keyword_lower) + r'\b', text_to_check):
            return True
        
        return False
    
    def _is_relevant_comment(self, comment):
        """Check if comment is relevant to the keyword"""
        if not hasattr(comment, 'body') or not comment.body:
            return False
            
        comment_text = comment.body.lower()
        
        # For generic keywords, be more flexible with matching
        if self.keyword in ['all', 'popular', 'technology']:
            return True  # Accept all comments for broad searches
        
        # Check for exact keyword match or partial match
        keyword_lower = self.keyword.lower()
        if keyword_lower in comment_text:
            return True
        
        # For generic terms, also check for word boundaries
        import re
        if re.search(r'\b' + re.escape(keyword_lower) + r'\b', comment_text):
            return True
        
        return False
    
    def process_data(self):
        """Process collected data and calculate sentiment scores"""
        print(f"Processing data and calculating sentiment scores for '{self.keyword}'...")
        
        for item in self.collected_data:
            # Clean text
            full_text = self.clean_text(item['full_text'])
            
            # Analyze sentiment
            sentiment_scores = self.analyze_sentiment(full_text)
            
            # Classify topics
            topics = self.classify_topic(full_text)
            
            # Create processed item
            processed_item = {
                'id': item['id'],
                'type': item['type'],
                'subreddit': item['subreddit'],
                'title': item['title'],
                'text': item['text'],
                'full_text': full_text,
                'topics': topics,
                'sentiment_vader': sentiment_scores['vader'],
                'sentiment_textblob': sentiment_scores['textblob'],
                'sentiment_combined': sentiment_scores['combined'],
                'score': item['score'],
                'upvote_ratio': item['upvote_ratio'],
                'num_comments': item['num_comments'],
                'created_utc': item['created_utc'],
                'author': item['author']
            }
            
            self.collected_data[self.collected_data.index(item)] = processed_item
        
        print(f"Processed {len(self.collected_data)} items for '{self.keyword}'")
    
    def calculate_topic_sentiment_scores(self):
        """Calculate sentiment scores by topic"""
        print(f"Calculating sentiment scores by topic for '{self.keyword}'...")
        
        topic_data = defaultdict(list)
        
        # Group data by topic
        for item in self.collected_data:
            for topic in item['topics']:
                topic_data[topic].append(item['sentiment_combined'])
        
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
        
        return topic_scores
    
    def save_data(self, filename_prefix=None):
        """Save collected data and sentiment scores"""
        if filename_prefix is None:
            filename_prefix = f"{self.keyword}_sentiment"
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save raw data
        if self.collected_data:
            df = pd.DataFrame(self.collected_data)
            csv_filename = f"{filename_prefix}_data_{timestamp}.csv"
            df.to_csv(csv_filename, index=False, encoding='utf-8')
            print(f"Data saved to: {csv_filename}")
        
        # Save topic scores
        topic_scores = self.calculate_topic_sentiment_scores()
        json_filename = f"{filename_prefix}_scores_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(topic_scores, f, indent=2, default=str)
        print(f"Scores saved to: {json_filename}")
        
        return csv_filename, json_filename, topic_scores
    
    def generate_report(self, topic_scores):
        """Generate a comprehensive sentiment analysis report"""
        print("\n" + "="*80)
        print(f"'{self.keyword.upper()}' REDDIT SENTIMENT ANALYSIS REPORT")
        print("="*80)
        
        total_items = len(self.collected_data)
        posts = len([item for item in self.collected_data if item['type'] == 'post'])
        comments = len([item for item in self.collected_data if item['type'] == 'comment'])
        subreddits = len(set(item['subreddit'] for item in self.collected_data))
        
        print(f"\nOVERALL STATISTICS:")
        print(f"   Keyword: {self.keyword.title()}")
        print(f"   Total Items Analyzed: {total_items}")
        print(f"   Posts: {posts}")
        print(f"   Comments: {comments}")
        print(f"   Subreddits Covered: {subreddits}")
        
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
    
    def run_analysis(self, limit_per_subreddit=150, save_results=True):
        """Run the complete sentiment analysis - optimized for 2025 data"""
        print(f"Starting '{self.keyword}' Reddit Sentiment Analysis for 2025...")
        print("="*60)
        print("Focus: 2025 data only")
        print(f"Target: {limit_per_subreddit} posts per subreddit for accurate monthly analysis")
        print("="*60)
        
        # Scrape data
        self.scrape_reddit_data(limit_per_subreddit)
        
        if not self.collected_data:
            print(f"No 2025 data collected for '{self.keyword}'. Exiting.")
            return None
        
        # Process data
        self.process_data()
        
        # Calculate scores
        topic_scores = self.calculate_topic_sentiment_scores()
        
        # Calculate monthly statistics
        monthly_stats = self.calculate_monthly_statistics()
        
        # Generate report
        self.generate_report(topic_scores)
        self.generate_monthly_report(monthly_stats)
        
        # Save results
        if save_results:
            csv_filename, json_filename, saved_topic_scores = self.save_data()
            print(f"\nAnalysis completed successfully!")
            print(f"Analyzed {len(self.collected_data)} Reddit posts and comments for '{self.keyword}'")
            print(f"Generated sentiment scores for {len(topic_scores)} topics")
            print(f"Monthly analysis: {len(monthly_stats)} months with data")
            return topic_scores, monthly_stats, csv_filename, json_filename
        
        return topic_scores, monthly_stats
    
    def calculate_monthly_statistics(self):
        """Calculate detailed monthly statistics for 2025"""
        print("Calculating monthly sentiment statistics for 2025...")
        
        monthly_data = defaultdict(list)
        
        for item in self.collected_data:
            # Convert timestamp to datetime
            item_date = datetime.fromtimestamp(item['created_utc'])
            month_year = item_date.strftime('%Y-%m')
            
            # Only include 2025 data
            if item_date.year == 2025:
                monthly_data[month_year].append(item['sentiment_combined'])
        
        # Calculate monthly statistics
        monthly_stats = {}
        for month, sentiments in monthly_data.items():
            if sentiments:
                monthly_stats[month] = {
                    'mean': np.mean(sentiments),
                    'median': np.median(sentiments),
                    'std': np.std(sentiments),
                    'count': len(sentiments),
                    'min': np.min(sentiments),
                    'max': np.max(sentiments),
                    'positive_ratio': len([s for s in sentiments if s > 60]) / len(sentiments),
                    'negative_ratio': len([s for s in sentiments if s < 40]) / len(sentiments),
                    'neutral_ratio': len([s for s in sentiments if 40 <= s <= 60]) / len(sentiments)
                }
        
        return monthly_stats
    
    def generate_monthly_report(self, monthly_stats):
        """Generate a detailed monthly sentiment report"""
        if not monthly_stats:
            print("\nNo monthly data available for 2025")
            return
        
        print(f"\nMONTHLY SENTIMENT ANALYSIS (2025)")
        print("-" * 80)
        print(f"{'Month':<10} {'Items':<8} {'Mean':<10} {'Positive%':<12} {'Negative%':<12} {'Neutral%':<10}")
        print("-" * 80)
        
        # Sort months chronologically
        sorted_months = sorted(monthly_stats.items())
        
        for month, data in sorted_months:
            print(f"{month:<10} {data['count']:<8} {data['mean']:<10.3f} {data['positive_ratio']*100:<11.1f}% {data['negative_ratio']*100:<11.1f}% {data['neutral_ratio']*100:<9.1f}%")
        
        # Find best and worst months
        if len(sorted_months) > 1:
            best_month = max(sorted_months, key=lambda x: x[1]['mean'])
            worst_month = min(sorted_months, key=lambda x: x[1]['mean'])
            
            print(f"\nBest Month: {best_month[0]} (sentiment: {best_month[1]['mean']:.3f}, {best_month[1]['count']} items)")
            print(f"Worst Month: {worst_month[0]} (sentiment: {worst_month[1]['mean']:.3f}, {worst_month[1]['count']} items)")
        
        print("-" * 80)

def main():
    """Main function to run the universal sentiment analysis"""
    company_name = input("Enter company name: ").strip()
    
    if not company_name:
        print("Please enter a valid company name.")
        return
    
    analyzer = UniversalSentimentAnalyzer(company_name)
    
    # Reddit API credentials
    client_id = "wctcj7m-eSnrNMQlK-Jhqw"
    client_secret = "m2bhP4UdcnVxww5j0zWQzQLkLiOX2A"
    user_agent = f"{company_name} sentiment analysis script by u/test"
    
    # Setup Reddit API
    if not analyzer.setup_reddit_api(client_id, client_secret, user_agent):
        print("Failed to connect to Reddit API. Exiting.")
        return
    
    # Run analysis
    result = analyzer.run_analysis(limit_per_subreddit=30)
    
    if result:
        print(f"\n{company_name.title()} sentiment analysis completed!")

if __name__ == "__main__":
    main()
