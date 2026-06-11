"""
    Define Document, DocumentChunk, ProcessingJob Models
"""

from django.db import models
from django.conf import settings
from pgvector.django import VectorField

class Document(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents"
    )
    title = models.CharField(max_length=30, null=False)
    s3_key = models.CharField(max_length=255, null=False)
    file_size = models.IntegerField(null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title}-{self.created_at}"


class DocumentChunk(models.Model):
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="documentChunks"
    )

    content = models.TextField()
    embedding = VectorField(dimensions=3072, null=True, blank=True)
    page_number = models.IntegerField()
    chunk_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document.title[0:15]}-{self.chunk_number}"

STATUS_CHOICES = [
    ('C', 'Created'),
    ('Q', 'Queued'),
    ('P', 'Processing'),
    ('S', 'Success'),
    ('F', 'Failed'),
]
class ProcessingJob(models.Model):
    document = models.OneToOneField(
        Document,
        on_delete=models.CASCADE,
    )

    status = models.CharField(
        max_length=1,
        choices=STATUS_CHOICES,
        default="C"
    )
    error = models.TextField(blank=True, null=True)
    retry_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.document}-{self.status}"





