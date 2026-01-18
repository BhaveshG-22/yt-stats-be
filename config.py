import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
FLASK_DEBUG = os.getenv('FLASK_DEBUG', False)
