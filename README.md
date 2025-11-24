# Universal Sentiment Analysis Platform

A comprehensive web application for analyzing sentiment from Reddit discussions and Google News articles. Built with Flask, this platform provides interactive dashboards with real-time sentiment analysis across 8 key topics.

## 🌟 Features

### Reddit Sentiment Analyzer
- **Real-time Reddit Data**: Scrapes Reddit discussions using PRAW API
- **8 Topic Categories**: Technology, Product Quality, Price, Design, Service, Innovation, Brand Image, User Experience
- **Interactive Dashboards**: Beautiful charts and visualizations
- **Monthly Trends**: Track sentiment over time
- **Company Analysis**: Analyze any company's Reddit sentiment

### Google News Sentiment Analyzer
- **News Article Analysis**: Fetches and analyzes Google News articles
- **RSS Feed Integration**: Real-time news sentiment analysis
- **Topic Classification**: Categorizes news by sentiment topics
- **Recent Articles**: View most recent news mentions
- **Interactive Dashboards**: News-specific visualizations

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements_api.txt
   ```

3. **Download NLTK data**
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('vader_lexicon')"
   ```

4. **Run the application**
   ```bash
   python sentiment_api.py
   ```

5. **Access the application**
   - Reddit Analyzer: http://localhost:5000
   - News Analyzer: http://localhost:5000/news

## 📋 Requirements

- Python 3.11+
- Flask
- PRAW (Reddit API)
- Pandas, NumPy
- TextBlob, VADER Sentiment
- NLTK
- Feedparser (for Google News)

All dependencies are listed in `requirements_api.txt`

## 🏗️ Project Structure

```
.
├── sentiment_api.py              # Main Flask application
├── universal_sentiment_analyzer.py    # Reddit sentiment analyzer
├── google_news_sentiment_analyzer.py # News sentiment analyzer
├── dashboard_generator.py        # Reddit dashboard generator
├── news_dashboard_generator.py   # News dashboard generator
├── requirements_api.txt          # Python dependencies
├── render.yaml                  # Render.com deployment config
├── Procfile                     # Process file for deployment
├── runtime.txt                  # Python version
└── README.md                    # This file
```

## 🌐 Deployment

### Deploy to Render.com

This application is ready to deploy on Render.com. Follow the detailed guide in `RENDER_DEPLOYMENT.md`.

**Quick Deploy:**
1. Push code to GitHub
2. Sign up at [Render.com](https://render.com)
3. Create new Web Service
4. Connect GitHub repository
5. Use these settings:
   - **Build Command:** `pip install -r requirements_api.txt && python -c "import nltk; nltk.download('punkt'); nltk.download('vader_lexicon')"`
   - **Start Command:** `python sentiment_api.py`

### Other Platforms

The application can also be deployed on:
- Railway
- Fly.io
- Heroku
- PythonAnywhere
- AWS/GCP/Azure

## 🔧 Configuration

### Reddit API Credentials

The application uses Reddit API credentials configured in `sentiment_api.py`. For production, consider using environment variables:

```python
REDDIT_CREDENTIALS = {
    'client_id': os.environ.get('REDDIT_CLIENT_ID'),
    'client_secret': os.environ.get('REDDIT_CLIENT_SECRET'),
    'user_agent': os.environ.get('REDDIT_USER_AGENT', 'Sentiment Analyzer')
}
```

## 📊 API Endpoints

- `GET /` - Reddit Sentiment Analyzer interface
- `GET /news` - Google News Sentiment Analyzer interface
- `POST /analyze` - Analyze Reddit sentiment for a company
- `POST /analyze-news` - Analyze Google News sentiment for a keyword
- `GET /dashboard/<company>` - View Reddit dashboard
- `GET /news-dashboard/<keyword>` - View News dashboard

## 🛠️ Technologies Used

- **Backend:** Flask (Python)
- **Data Processing:** Pandas, NumPy
- **Sentiment Analysis:** VADER, TextBlob
- **NLP:** NLTK
- **APIs:** Reddit (PRAW), Google News RSS
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **Visualization:** Chart.js for interactive charts

## 📝 License

This project is open source and available for use.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

**Built with ❤️ using Flask and Python**

