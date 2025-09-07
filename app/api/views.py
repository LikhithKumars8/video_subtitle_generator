"""Views for the API app."""

from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from app.core.models import Video, Subtitle, TextToSpeech, VideoSummary
from app.api.serializers import (
    VideoSerializer, VideoCreateSerializer,
    SubtitleSerializer, SubtitleCreateSerializer,
    TextToSpeechSerializer, VideoSummarySerializer
)
from app.services.tasks import (
    process_video_task,
    generate_subtitles_task,
    generate_tts_task,
    generate_summary_task
)


class VideoListCreateView(generics.ListCreateAPIView):
    """API view for listing and creating videos."""
    queryset = Video.objects.all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        """Return the appropriate serializer class based on the request method."""
        if self.request.method == 'POST':
            return VideoCreateSerializer
        return VideoSerializer
    
    def perform_create(self, serializer):
        """Create a new video and start processing it."""
        video = serializer.save(status='pending')
        # Start processing the video asynchronously
        process_video_task.delay(video.id)


class VideoDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating, and deleting a video."""
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    permission_classes = [permissions.IsAuthenticated]


class SubtitleListCreateView(generics.ListCreateAPIView):
    """API view for listing and creating subtitles for a video."""
    serializer_class = SubtitleSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return the subtitles for the specified video."""
        video_id = self.kwargs.get('video_id')
        return Subtitle.objects.filter(video_id=video_id).order_by('language_code')
    
    def get_serializer_class(self):
        """Return the appropriate serializer class based on the request method."""
        if self.request.method == 'POST':
            return SubtitleCreateSerializer
        return SubtitleSerializer
    
    def perform_create(self, serializer):
        """Create a new subtitle and start generating it."""
        video_id = self.kwargs.get('video_id')
        video = get_object_or_404(Video, id=video_id)
        subtitle = serializer.save(video=video, status='pending')
        # Start generating subtitles asynchronously
        generate_subtitles_task.delay(subtitle.id)


class SubtitleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating, and deleting a subtitle."""
    queryset = Subtitle.objects.all()
    serializer_class = SubtitleSerializer
    permission_classes = [permissions.IsAuthenticated]


class TextToSpeechCreateView(generics.CreateAPIView):
    """API view for creating text-to-speech for a subtitle."""
    serializer_class = TextToSpeechSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Create a new text-to-speech and start generating it."""
        subtitle_id = self.kwargs.get('subtitle_id')
        subtitle = get_object_or_404(Subtitle, id=subtitle_id)
        tts = serializer.save(subtitle=subtitle, status='pending')
        # Start generating text-to-speech asynchronously
        generate_tts_task.delay(tts.id)


class TextToSpeechDetailView(generics.RetrieveAPIView):
    """API view for retrieving text-to-speech."""
    queryset = TextToSpeech.objects.all()
    serializer_class = TextToSpeechSerializer
    permission_classes = [permissions.IsAuthenticated]


class VideoSummaryCreateView(generics.CreateAPIView):
    """API view for creating a summary for a video."""
    serializer_class = VideoSummarySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Create a new summary and start generating it."""
        video_id = self.kwargs.get('video_id')
        video = get_object_or_404(Video, id=video_id)
        summary = serializer.save(video=video, status='pending', title='', summary='')
        # Start generating summary asynchronously
        generate_summary_task.delay(summary.id)


class VideoSummaryDetailView(generics.RetrieveAPIView):
    """API view for retrieving a video summary."""
    queryset = VideoSummary.objects.all()
    serializer_class = VideoSummarySerializer
    permission_classes = [permissions.IsAuthenticated]


class VimeoWebhookView(APIView):
    """API view for handling Vimeo webhooks."""
    permission_classes = [permissions.AllowAny]  # Webhooks don't have authentication
    
    def post(self, request, *args, **kwargs):
        """Handle Vimeo webhook events."""
        # Process the webhook payload
        payload = request.data
        
        # Extract video information from the payload
        video_uri = payload.get('video_uri')
        if video_uri:
            # Extract the Vimeo ID from the URI (format: /videos/12345678)
            vimeo_id = video_uri.split('/')[-1]
            
            # Find the video in our database
            try:
                video = Video.objects.get(vimeo_id=vimeo_id)
                
                # Update the video status based on the webhook event
                event_type = payload.get('event_type')
                if event_type == 'video.upload.complete':
                    # Video upload is complete, start processing
                    video.status = 'processing'
                    video.save(update_fields=['status'])
                    process_video_task.delay(video.id)
                
                return Response({'status': 'success'}, status=status.HTTP_200_OK)
            except Video.DoesNotExist:
                return Response(
                    {'error': f'Video with Vimeo ID {vimeo_id} not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return Response(
            {'error': 'Invalid webhook payload'},
            status=status.HTTP_400_BAD_REQUEST
        )