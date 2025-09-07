# Video Subtitle Generator

A Django-based application for generating subtitles, text-to-speech, and summaries from videos using AI services.

## Features

- Video upload and processing via Vimeo API
- Audio extraction from videos
- Multi-language subtitle generation using OpenAI Whisper (English, Hindi, Marathi, Kannada)
- Text-to-speech generation from subtitles using Google Gemini AI
- Video summary and title generation using RAG with LangChain
- AWS S3 integration for storing subtitle files
- RESTful API with Swagger documentation
- Asynchronous task processing with Celery and Redis

## Tech Stack

- **Backend**: Django, Django REST Framework
- **Database**: PostgreSQL
- **Storage**: AWS S3
- **AI Services**: OpenAI Whisper, Google Gemini AI
- **Vector Databases**: FAISS (development), ChromaDB (production)
- **Task Queue**: Celery with Redis
- **Containerization**: Docker, Docker Compose

## Setup

### Prerequisites

- Docker and Docker Compose
- Vimeo API credentials
- OpenAI API key
- Google Gemini API key
- AWS S3 bucket and credentials

### Environment Variables

Create a `.env` file in the project root with the following variables:

```
# Django
DJANGO_SECRET_KEY=your_django_secret_key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=video_subtitle_generator
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432

# Vimeo API
VIMEO_CLIENT_ID=your_vimeo_client_id
VIMEO_CLIENT_SECRET=your_vimeo_client_secret
VIMEO_ACCESS_TOKEN=your_vimeo_access_token

# AWS S3
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_STORAGE_BUCKET_NAME=your_bucket_name
AWS_S3_REGION_NAME=your_aws_region

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Google Gemini
GOOGLE_API_KEY=your_google_api_key

# Redis
REDIS_URL=redis://redis:6379/0

# ChromaDB
CHROMA_PERSIST_DIRECTORY=/app/data/chroma
```

### Running with Docker

1. Build and start the containers:

```bash
docker-compose up -d --build
```

2. Run migrations:

```bash
docker-compose exec web python manage.py migrate
```

3. Create a superuser (optional):

```bash
docker-compose exec web python manage.py createsuperuser
```

4. Access the application:
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/
   - API Documentation: http://localhost:8000/api/docs/

## API Endpoints

- `POST /api/videos/`: Upload a video from Vimeo
- `GET /api/videos/`: List all videos
- `GET /api/videos/{id}/`: Get video details
- `POST /api/videos/{id}/subtitles/`: Generate subtitles for a video
- `GET /api/videos/{id}/subtitles/`: List subtitles for a video
- `GET /api/subtitles/{id}/`: Get subtitle details
- `POST /api/videos/{id}/tts/`: Generate text-to-speech from subtitles
- `GET /api/tts/{id}/`: Get text-to-speech details
- `POST /api/videos/{id}/summary/`: Generate summary for a video
- `GET /api/summaries/{id}/`: Get summary details
- `POST /api/webhooks/vimeo/`: Vimeo webhook endpoint

## Development

### Running Tests

```bash
docker-compose exec web pytest
```

### Accessing Logs

```bash
docker-compose logs -f web
docker-compose logs -f celery
```

## License

MIT