# YouTube Channel Data Scraper - Complete Build Guide

## Overview
This guide walks you through building a REST API that extracts detailed video metrics from any YouTube channel. The API accepts a channel URL and returns comprehensive data on all videos or a specified number of videos.

## Prerequisites
- Python 3.8+
- YouTube Data API key (free tier available)
- Google Cloud Project setup
- pip (Python package manager)

## Step 1: Set Up Google Cloud & YouTube API

### 1.1 Create a Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Create Project"
3. Name it (e.g., "YouTube Data Scraper")
4. Wait for creation to complete

### 1.2 Enable YouTube Data API v3
1. In Cloud Console, search for "YouTube Data API v3"
2. Click on it and press "Enable"
3. Go to "Credentials" in the left sidebar
4. Click "Create Credentials" → "API Key"
5. Copy your API key and save it securely

### 1.3 Set API Restrictions (Optional but Recommended)
- Click on your API key
- Under "API restrictions," select "YouTube Data API v3"
- Under "Application restrictions," select "HTTP referrers"
- Add your domain (or skip for development)

## Step 2: Install Required Dependencies

```bash
pip install flask flask-cors google-auth-oauthlib google-auth-httplib2 google-api-python-client python-dotenv requests
```

**What each package does:**
- `flask` - Web framework for building the API
- `flask-cors` - Handle cross-origin requests
- `google-api-python-client` - Official YouTube API client
- `python-dotenv` - Manage environment variables (API keys)
- `requests` - HTTP library for additional data fetching

## Step 3: Create Project Structure

```
youtube-scraper/
│
├── .env                 # API keys (DO NOT commit)
├── .gitignore           # Exclude .env and __pycache__
├── requirements.txt     # List of dependencies
├── app.py               # Main Flask app
├── youtube_service.py   # YouTube API logic
├── data_processor.py    # Data extraction & processing
└── config.py            # Configuration settings
```

## Step 4: Set Up Environment Variables

Create a `.env` file in your project root:

```
YOUTUBE_API_KEY=your_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
```

Create `.gitignore`:

```
.env
__pycache__/
*.pyc
.DS_Store
venv/
```

## Step 5: Build the Core Modules

### 5.1 config.py - Configuration

```python
import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
FLASK_DEBUG = os.getenv('FLASK_DEBUG', False)
```

### 5.2 youtube_service.py - YouTube API Integration

```python
from googleapiclient.discovery import build
from config import YOUTUBE_API_KEY
import re

youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

def get_channel_id_from_url(channel_url):
    """Extract channel ID from various YouTube URL formats"""
    # Handle @username format
    if '@' in channel_url:
        username = channel_url.split('@')[-1].split('?')[0]
        request = youtube.search().list(q=username, type='channel', part='id', maxResults=1)
        response = request.execute()
        if response['items']:
            return response['items'][0]['id']['channelId']
    
    # Handle /channel/ID format
    if '/channel/' in channel_url:
        return channel_url.split('/channel/')[-1].split('?')[0]
    
    # Handle /c/username format
    if '/c/' in channel_url:
        username = channel_url.split('/c/')[-1].split('?')[0]
        request = youtube.search().list(q=username, type='channel', part='id', maxResults=1)
        response = request.execute()
        if response['items']:
            return response['items'][0]['id']['channelId']
    
    raise ValueError("Invalid YouTube channel URL format")

def get_channel_videos(channel_id, max_results=None):
    """Get all video IDs from a channel"""
    video_ids = []
    request = youtube.search().list(
        channelId=channel_id,
        part='id',
        order='date',
        maxResults=50,
        type='video'
    )
    
    while request and (max_results is None or len(video_ids) < max_results):
        response = request.execute()
        for item in response.get('items', []):
            if len(video_ids) >= max_results and max_results:
                break
            video_ids.append(item['id']['videoId'])
        
        if 'nextPageToken' in response and (max_results is None or len(video_ids) < max_results):
            request = youtube.search().list(
                channelId=channel_id,
                part='id',
                order='date',
                maxResults=50,
                pageToken=response['nextPageToken'],
                type='video'
            )
        else:
            break
    
    return video_ids

def get_video_details(video_ids):
    """Fetch detailed statistics for videos"""
    videos = []
    
    for i in range(0, len(video_ids), 50):  # API limit: 50 per request
        batch = video_ids[i:i+50]
        request = youtube.videos().list(
            id=','.join(batch),
            part='snippet,statistics,contentDetails'
        )
        response = request.execute()
        videos.extend(response.get('items', []))
    
    return videos
```

### 5.3 data_processor.py - Data Extraction & Metrics

```python
from datetime import datetime
import re

def extract_keywords_from_description(description):
    """Extract hashtags as keywords"""
    return [tag for tag in description.split() if tag.startswith('#')]

def count_links_in_description(description):
    """Count URLs in description"""
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return len(re.findall(url_pattern, description))

def count_words(text):
    """Count words in text"""
    return len(text.split())

def calculate_engagement_rate(likes, comments, views):
    """Calculate engagement rate as percentage"""
    if views == 0:
        return 0
    return round(((int(likes) + int(comments)) / int(views)) * 100, 2)

def parse_duration(iso_duration):
    """Convert ISO 8601 duration to seconds"""
    # Format: PT[n]H[n]M[n]S
    pattern = r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?'
    match = re.match(pattern, iso_duration)
    if match:
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)
        return hours * 3600 + minutes * 60 + seconds
    return 0

def format_video_data(video):
    """Extract and format all required fields from video object"""
    snippet = video['snippet']
    stats = video['statistics']
    
    description = snippet.get('description', '')
    views = stats.get('viewCount', '0')
    likes = stats.get('likeCount', '0')
    comments = stats.get('commentCount', '0')
    
    return {
        'ID': video['id'],
        'TITLE': snippet['title'],
        'DESCRIPTION': description,
        'DURATION': parse_duration(video['contentDetails']['duration']),
        'STATUS': 'published',  # All fetched videos are published
        'DATE_PUBLISHED': snippet['publishedAt'],
        'KEYWORDS': ', '.join(extract_keywords_from_description(description)),
        'VIEWS': int(views),
        'YT_LIKES': int(likes),
        'YT_COMMENTS': int(comments),
        'DESC_LINK_COUNT': count_links_in_description(description),
        'DESC_WORD_COUNT': count_words(description),
        'CREATOR_SUGGESTED': 'N/A',  # Not available via API
        'ENGAGEMENT_RATE': calculate_engagement_rate(likes, comments, views)
    }

def process_videos(videos):
    """Process all videos and return formatted data"""
    processed = []
    for video in videos:
        try:
            processed.append(format_video_data(video))
        except Exception as e:
            print(f"Error processing video {video['id']}: {str(e)}")
    
    return processed
```

### 5.4 app.py - Flask API

```python
from flask import Flask, request, jsonify
from flask_cors import CORS
from youtube_service import get_channel_id_from_url, get_channel_videos, get_video_details
from data_processor import process_videos
import traceback

app = Flask(__name__)
CORS(app)

@app.route('/api/scrape', methods=['POST'])
def scrape_channel():
    """
    POST endpoint to scrape YouTube channel data
    
    Request body:
    {
        "channel_url": "https://www.youtube.com/@channelname",
        "max_videos": 10  (optional, omit for all videos)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'channel_url' not in data:
            return jsonify({'error': 'Missing required field: channel_url'}), 400
        
        channel_url = data['channel_url']
        max_videos = data.get('max_videos', None)  # None = all videos
        
        # Get channel ID from URL
        channel_id = get_channel_id_from_url(channel_url)
        
        # Get video IDs
        video_ids = get_channel_videos(channel_id, max_results=max_videos)
        
        if not video_ids:
            return jsonify({'error': 'No videos found in channel'}), 404
        
        # Get video details
        videos = get_video_details(video_ids)
        
        # Process and format data
        processed_data = process_videos(videos)
        
        return jsonify({
            'success': True,
            'channel_url': channel_url,
            'total_videos_scraped': len(processed_data),
            'data': processed_data
        }), 200
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

@app.route('/', methods=['GET'])
def index():
    """API documentation"""
    return jsonify({
        'name': 'YouTube Channel Data Scraper API',
        'version': '1.0.0',
        'endpoints': {
            'POST /api/scrape': 'Scrape YouTube channel data',
            'GET /api/health': 'Health check'
        },
        'example_request': {
            'channel_url': 'https://www.youtube.com/@channelname',
            'max_videos': 10
        }
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

## Step 6: Create requirements.txt

```
Flask==2.3.3
flask-cors==4.0.0
google-auth-oauthlib==1.1.0
google-auth-httplib2==0.2.0
google-api-python-client==2.100.0
python-dotenv==1.0.0
requests==2.31.0
```

## Step 7: Run the API

```bash
# Install dependencies
pip install -r requirements.txt

# Run the Flask app
python app.py
```

The API will start at `http://localhost:5000`

## Step 8: Test the API

### Using cURL
```bash
curl -X POST http://localhost:5000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{
    "channel_url": "https://www.youtube.com/@channelname",
    "max_videos": 10
  }'
```

### Using Python
```python
import requests

response = requests.post('http://localhost:5000/api/scrape', json={
    'channel_url': 'https://www.youtube.com/@channelname',
    'max_videos': 10  # Remove this to get all videos
})

print(response.json())
```

### Using JavaScript/Fetch
```javascript
fetch('http://localhost:5000/api/scrape', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        channel_url: 'https://www.youtube.com/@channelname',
        max_videos: 10
    })
})
.then(res => res.json())
.then(data => console.log(data))
```

## API Response Format

```json
{
    "success": true,
    "channel_url": "https://www.youtube.com/@channelname",
    "total_videos_scraped": 10,
    "data": [
        {
            "ID": "dQw4w9WgXcQ",
            "TITLE": "Video Title",
            "DESCRIPTION": "Video description...",
            "DURATION": 215,
            "STATUS": "published",
            "DATE_PUBLISHED": "2023-01-15T10:30:00Z",
            "KEYWORDS": "#music #pop",
            "VIEWS": 50000,
            "YT_LIKES": 1200,
            "YT_COMMENTS": 350,
            "DESC_LINK_COUNT": 2,
            "DESC_WORD_COUNT": 45,
            "CREATOR_SUGGESTED": "N/A",
            "ENGAGEMENT_RATE": 3.1
        }
    ]
}
```

## API Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| channel_url | string | Yes | YouTube channel URL (supports @username, /c/, /channel/ formats) |
| max_videos | integer | No | Number of videos to scrape (default: all videos) |

## Supported URL Formats

- `https://www.youtube.com/@channelname`
- `https://www.youtube.com/c/channelname`
- `https://www.youtube.com/channel/UC1234567890`

## API Rate Limits

YouTube API has quota limits:
- Free tier: 10,000 units/day
- Most operations cost 1-100 units
- Video listing: ~1 unit per video
- Video details: ~1 unit per video

Calculate costs: [YouTube API Pricing](https://developers.google.com/youtube/v3/docs/videos/list)

## Deployment

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app.py
```

### Using Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app.py"]
```

Build and run:
```bash
docker build -t youtube-scraper .
docker run -p 5000:8000 -e YOUTUBE_API_KEY=your_key youtube-scraper
```

## Troubleshooting

**"Invalid API key"**: Check that your API key is correct in `.env` and the YouTube Data API is enabled in Google Cloud Console.

**"Channel not found"**: Verify the URL format and that the channel exists. Try different URL formats.

**"quotaExceeded"**: You've hit the daily quota limit. Wait until the next day or upgrade your quota in Google Cloud Console.

**No likes/comments data**: YouTube hides like counts on some videos. This is normal.

## Notes

- The API extracts what YouTube provides publicly
- Private/unlisted videos won't be fetched
- Community posts and Shorts have limited statistics
- Caching responses is recommended to reduce quota usage
- Consider rate limiting the endpoint in production

## Next Steps

1. Add database storage (MongoDB, PostgreSQL)
2. Implement result caching
3. Add batch processing for multiple channels
4. Create a frontend dashboard
5. Add CSV/Excel export functionality
6. Implement authentication for the API