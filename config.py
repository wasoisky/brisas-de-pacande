import os
from dotenv import load_dotenv

# Cargar variables del archivo .env
load_dotenv()

class Config:
    # Clave de seguridad de Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'clave_secreta_brisas_123')
    
    # URL de conexión a PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración base de Swagger
    SWAGGER = {
        'title': 'API Brisas de Pacandé',
        'uiversion': 3
    }