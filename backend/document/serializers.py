from rest_framework import serializers

from .models import ProcessingJob

class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProcessingJob
        fields = '__all__'