"""Custom storage backends for the video subtitle generator project."""

from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class MediaStorage(S3Boto3Storage):
    """Custom storage backend for media files in S3.
    
    This storage backend is used to store media files in S3 bucket.
    It sets the location to 'media' and makes files publicly accessible.
    """
    location = 'media'
    file_overwrite = False
    default_acl = 'public-read'


class SubtitleStorage(S3Boto3Storage):
    """Custom storage backend for subtitle files in S3.
    
    This storage backend is used to store subtitle files (VTT/SRT) in S3 bucket.
    It sets the location to 'subtitles' and makes files publicly accessible.
    """
    location = 'subtitles'
    file_overwrite = True
    default_acl = 'public-read'