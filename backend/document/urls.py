from django.urls import path

from document import views

urlpatterns = [
    path('upload/', views.upload_document, name='upload_document'),
    path('jobstatus/<int:id>/', views.jobStatus, name='job_status')
]