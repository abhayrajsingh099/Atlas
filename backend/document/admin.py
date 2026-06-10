from django.contrib import admin
from document.models import Document, ProcessingJob, DocumentChunk

admin.site.register(Document)
admin.site.register(DocumentChunk)
admin.site.register(ProcessingJob)
