# 🕷️ Advanced Web Scraping API

A powerful, production-ready web scraping API built with Python FastAPI, featuring multiple scraping strategies, elegant dashboard, and comprehensive data export capabilities.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

### 🚀 Multiple Scraping Strategies
- **HTML Scraper**: Fast scraping for static pages using `aiohttp` and `BeautifulSoup`
- **Selenium Scraper**: JavaScript-rendered pages with Chrome headless
- **Playwright Support**: Modern browser automation (extensible)

### 🔒 Security & Authentication
- API Key-based authentication
- Per-key rate limiting (per minute and per hour)
- Secure key hashing with SHA-256
- CORS configuration

### ⚡ Performance & Scalability
- Async/await throughout for high performance
- Background job processing with queue system
- Redis-backed caching and job queue
- Concurrent request handling

### 📊 Data Extraction & Export
- **Custom Selectors**: CSS and XPath support
- **Automatic Extraction**: Images, links, metadata
- **Multiple Export Formats**: JSON, CSV, XML, Excel
- Screenshot capture (for JS scrapers)

### 🎨 Elegant Web Dashboard
- Beautiful, modern UI with gradient design
- Real-time job monitoring
- API key management interface
- Interactive documentation
- One-click data export

### 🔧 Developer Experience
- Comprehensive API documentation (Swagger UI & ReDoc)
- Docker & Docker Compose support
- Easy configuration via environment variables
- Health check endpoints
- Detailed error messages

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [API Usage](#-api-usage)
- [Dashboard](#-dashboard)
- [Docker Deployment](#-docker-deployment)
- [API Documentation](#-api-documentation)
- [Examples](#-examples)
- [Architecture](#-architecture)
- [Contributing](#-contributing)

## 🚀 Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/webscrapeAPI.git
cd webscrapeAPI

# Start with Docker Compose
docker-compose up -d

# Access the dashboard
open http://localhost:8000
```

### Manual Installation

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Copy environment configuration
cp ../.env.example ../.env

# Run the server
uvicorn app.main:app --reload
```

## 📦 Installation

### Prerequisites

- Python 3.11 or higher
- Redis (for job queue)
- Chrome/Chromium (for Selenium scraping)

### Step-by-Step Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/webscrapeAPI.git
cd webscrapeAPI
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp ../.env.example ../.env
# Edit .env with your settings
```

5. **Start Redis** (if not using Docker)
```bash
redis-server
```

6. **Run the API**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## ⚙️ Configuration

Edit the `.env` file to configure the API:

```bash
# API Configuration
API_TITLE=Advanced Web Scraping API
API_VERSION=1.0.0
API_HOST=0.0.0.0
API_PORT=8000

# Security
SECRET_KEY=your-secret-key-here-change-in-production
API_KEY_HEADER=X-API-Key

# Database
DATABASE_URL=sqlite:///./scraping.db

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# Scraping Configuration
MAX_CONCURRENT_JOBS=5
REQUEST_TIMEOUT=30

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Storage
EXPORT_DIR=./exports
MAX_EXPORT_AGE_DAYS=7
```

## 🔑 API Usage

### 1. Create an API Key

```bash
curl -X POST "http://localhost:8000/api/auth/keys" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My API Key",
    "description": "For my scraping project",
    "rate_limit_per_minute": 60,
    "rate_limit_per_hour": 1000
  }'
```

Response:
```json
{
  "id": 1,
  "key": "your-api-key-here",
  "name": "My API Key",
  "message": "API key created successfully. Save this key - it won't be shown again!"
}
```

### 2. Quick Scrape

```bash
curl -X GET "http://localhost:8000/api/scrape/quick?url=https://example.com" \
  -H "X-API-Key: your-api-key-here"
```

### 3. Advanced Scraping with Selectors

```bash
curl -X POST "http://localhost:8000/api/scrape" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "scraper_type": "html",
    "selectors": [
      {
        "name": "title",
        "selector": "h1",
        "selector_type": "css"
      },
      {
        "name": "paragraphs",
        "selector": "p",
        "selector_type": "css",
        "multiple": true
      }
    ],
    "extract_images": true,
    "extract_links": true
  }'
```

Response:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "url": "https://example.com",
  "created_at": "2024-01-15T10:30:00Z",
  "message": "Scraping job created and queued for processing"
}
```

### 4. Check Job Status

```bash
curl -X GET "http://localhost:8000/api/jobs/550e8400-e29b-41d4-a716-446655440000" \
  -H "X-API-Key: your-api-key-here"
```

### 5. Export Data

```bash
curl -X POST "http://localhost:8000/api/jobs/550e8400-e29b-41d4-a716-446655440000/export" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "550e8400-e29b-41d4-a716-446655440000",
    "format": "csv"
  }'
```

## 🎨 Dashboard

Access the web dashboard at `http://localhost:8000`

### Features:
- **Quick Scrape**: Instant scraping with visual results
- **Job Management**: Monitor all scraping jobs
- **API Key Management**: Create and manage API keys
- **Interactive Documentation**: Built-in API docs

## 🐳 Docker Deployment

### Development

```bash
docker-compose up -d
```

### Production with Nginx

```bash
docker-compose --profile production up -d
```

This starts:
- FastAPI application
- Redis for job queue
- Nginx reverse proxy

### Docker Commands

```bash
# View logs
docker-compose logs -f api

# Restart services
docker-compose restart

# Stop all services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Statistics**: http://localhost:8000/stats

## 🎯 Examples

### Python Client Example

```python
import requests

API_BASE = "http://localhost:8000"
API_KEY = "your-api-key-here"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Create scraping job
response = requests.post(
    f"{API_BASE}/api/scrape",
    headers=headers,
    json={
        "url": "https://news.ycombinator.com",
        "scraper_type": "html",
        "selectors": [
            {
                "name": "headlines",
                "selector": ".titleline > a",
                "selector_type": "css",
                "multiple": True
            }
        ]
    }
)

job = response.json()
job_id = job["job_id"]

# Poll for results
import time
while True:
    response = requests.get(
        f"{API_BASE}/api/jobs/{job_id}",
        headers=headers
    )
    job_status = response.json()

    if job_status["status"] == "completed":
        print("Headlines:", job_status["data"]["extracted_data"]["headlines"])
        break
    elif job_status["status"] == "failed":
        print("Error:", job_status["error_message"])
        break

    time.sleep(1)
```

### JavaScript/Node.js Example

```javascript
const API_BASE = 'http://localhost:8000';
const API_KEY = 'your-api-key-here';

async function scrapeWebsite() {
    // Create job
    const response = await fetch(`${API_BASE}/api/scrape`, {
        method: 'POST',
        headers: {
            'X-API-Key': API_KEY,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            url: 'https://example.com',
            scraper_type: 'html',
            extract_images: true,
            extract_links: true
        })
    });

    const job = await response.json();

    // Poll for results
    while (true) {
        const statusResponse = await fetch(
            `${API_BASE}/api/jobs/${job.job_id}`,
            {
                headers: { 'X-API-Key': API_KEY }
            }
        );

        const status = await statusResponse.json();

        if (status.status === 'completed') {
            console.log('Results:', status.data);
            break;
        } else if (status.status === 'failed') {
            console.error('Error:', status.error_message);
            break;
        }

        await new Promise(resolve => setTimeout(resolve, 1000));
    }
}

scrapeWebsite();
```

## 🏗️ Architecture

```
webscrapeAPI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration management
│   │   ├── models.py            # Database models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── database.py          # Database connection
│   │   ├── auth.py              # Authentication
│   │   ├── scraper/             # Scraping engine
│   │   │   ├── base.py
│   │   │   ├── html_scraper.py
│   │   │   └── selenium_scraper.py
│   │   ├── routes/              # API routes
│   │   │   ├── scraping.py
│   │   │   ├── auth.py
│   │   │   └── jobs.py
│   │   └── utils/               # Utilities
│   │       ├── rate_limiter.py
│   │       └── export.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                     # Web dashboard
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔒 Security Best Practices

1. **Always use HTTPS in production**
2. **Change the SECRET_KEY** in `.env`
3. **Set strong rate limits** for API keys
4. **Use environment variables** for sensitive data
5. **Regularly rotate API keys**
6. **Enable firewall rules** for Redis and database
7. **Keep dependencies updated**

## 📈 Performance Tips

1. **Use HTML scraper** for static pages (fastest)
2. **Implement caching** for frequently scraped URLs
3. **Adjust MAX_CONCURRENT_JOBS** based on your resources
4. **Use Redis for job queue** in production
5. **Enable Nginx** for load balancing
6. **Monitor resource usage** with health check endpoint

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the amazing web framework
- BeautifulSoup for HTML parsing
- Selenium for browser automation
- The open-source community

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the [API Documentation](http://localhost:8000/docs)
- Review existing issues and discussions

## 🗺️ Roadmap

- [ ] Playwright scraper implementation
- [ ] Webhook notifications for job completion
- [ ] Advanced scheduling with cron syntax
- [ ] Proxy rotation support
- [ ] CAPTCHA solving integration
- [ ] GraphQL API support
- [ ] Kubernetes deployment configs
- [ ] Metrics and monitoring dashboard

---

Made with ❤️ by the Web Scraping API Team
