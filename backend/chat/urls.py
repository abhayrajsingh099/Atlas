from django.urls import path
from chat import views

urlpatterns = [
    path('question/', views.question, name='question')
]