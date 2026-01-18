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
            if max_results and len(video_ids) >= max_results:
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
