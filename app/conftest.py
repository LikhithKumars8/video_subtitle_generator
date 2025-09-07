import pytest
from django.conf import settings


@pytest.fixture(autouse=True)
def setup_test_environment(settings):
    """Set up the test environment with appropriate settings."""
    # Use in-memory database for testing
    settings.DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }
    
    # Use local file storage for testing
    settings.DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'
    settings.MEDIA_ROOT = '/tmp/test_media/'
    settings.MEDIA_URL = '/media/'
    
    # Set debug to True for testing
    settings.DEBUG = True
    
    # Set test API keys
    settings.OPENAI_API_KEY = 'test_openai_api_key'
    settings.GOOGLE_API_KEY = 'test_google_api_key'
    settings.VIMEO_CLIENT_ID = 'test_vimeo_client_id'
    settings.VIMEO_CLIENT_SECRET = 'test_vimeo_client_secret'
    settings.VIMEO_ACCESS_TOKEN = 'test_vimeo_access_token'
    
    # Set test AWS credentials
    settings.AWS_ACCESS_KEY_ID = 'test_aws_access_key_id'
    settings.AWS_SECRET_ACCESS_KEY = 'test_aws_secret_access_key'
    settings.AWS_STORAGE_BUCKET_NAME = 'test-bucket'
    settings.AWS_S3_REGION_NAME = 'us-east-1'
    
    # Set test supported languages
    settings.SUPPORTED_LANGUAGES = {
        'en': 'English',
        'hi': 'Hindi',
        'mr': 'Marathi',
        'kn': 'Kannada'
    }