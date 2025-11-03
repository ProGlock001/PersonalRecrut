import os

class Config:
    SECRET_KEY = '1234'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file size
    
    # Настройки для встроенной OCEAN модели
    FRAME_EXTRACTION_RATE = 1  # кадр в секунду
    NUM_FRAMES_TO_ANALYZE = 5  # количество анализируемых кадров
    MODEL_INPUT_SIZE = (224, 224)  # размер входного изображения для модели
    
    # Настройки анализа видео
    MIN_VIDEO_DURATION = 1  # минимальная длительность видео в секундах
    MAX_VIDEO_DURATION = 300  # максимальная длительность видео в секундах
    
    # Настройки OCEAN анализа
    OCEAN_TRAITS = ['openness', 'conscientiousness', 'extraversion', 'agreeableness', 'neuroticism']
    
    # Настройки базы данных
    DATABASE_PATH = 'database.db'
    
    # Настройки безопасности
    SESSION_TIMEOUT = 3600  # время жизни сессии в секундах (1 час)

# Дополнительные конфигурации для разных окружений
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///test_database.db'

# Словарь для выбора конфигурации
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name=None):
    """Возвращает конфигурацию по имени"""
    if config_name is None:
        config_name = os.getenv('FLASK_CONFIG', 'default')
    return config.get(config_name, DevelopmentConfig)