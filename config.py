from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv('TELEGRAM_TOKEN')
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
DEFAULT_CITY = os.getenv('DEFAULT_CITY', '')

if not TOKEN:
    raise RuntimeError('TELEGRAM_TOKEN not set in .env')
