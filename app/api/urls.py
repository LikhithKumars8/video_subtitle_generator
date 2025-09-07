"""URL Configuration for the API app."""

from django.urls import path
from app.api import views

urlpatterns = [
    # Video endpoints
    path('videos/', views.VideoListCreateView.as_view(), name='video-list-create'),
    path('videos/<int:pk>/', views.VideoDetailView.as_view(), name='video-detail'),
    
    # Subtitle endpoints
    path('videos/<int:video_id>/subtitles/', views.SubtitleListCreateView.as_view(), name='subtitle-list-create'),
    path('subtitles/<int:pk>/', views.SubtitleDetailView.as_view(), name='subtitle-detail'),
    
    # Text-to-Speech endpoints
    path('subtitles/<int:subtitle_id>/tts/', views.TextToSpeechCreateView.as_view(), name='tts-create'),
    path('tts/<int:pk>/', views.TextToSpeechDetailView.as_view(), name='tts-detail'),
    
    # Summary endpoints
    path('videos/<int:video_id>/summary/', views.VideoSummaryCreateView.as_view(), name='summary-create'),
    path('summary/<int:pk>/', views.VideoSummaryDetailView.as_view(), name='summary-detail'),
    
    # Vimeo webhook endpoint
    path('webhooks/vimeo/', views.VimeoWebhookView.as_view(), name='vimeo-webhook'),
]