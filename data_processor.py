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
