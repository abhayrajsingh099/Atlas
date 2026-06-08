from django.contrib import admin
from document.models import Document, ProcessingJob

admin.site.register(Document)
admin.site.register(ProcessingJob)
