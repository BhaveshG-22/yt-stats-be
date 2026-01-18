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
        data = request.get_json(silent=True)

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
    app.run(debug=True, host='0.0.0.0', port=5001)
