import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration de l'application"""
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', False)
    
    # Configuration du scoring
    THEMATIC_WEIGHTS = {
        'passwords': 0.40,      # 40%
        'web_browsing': 0.30,   # 30%
        'emails': 0.20,         # 20%
        'social_media': 0.10    # 10%
    }
    
    # Seuils de niveau de risque
    RISK_LEVELS = {
        'low': (0, 33),
        'moderate': (33, 67),
        'high': (67, 100)
    }
