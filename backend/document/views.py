from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from django.shortcuts import get_object_or_404
from django.db import transaction

from document.models import Document, ProcessingJob
from document.serializers import JobSerializer

from document.utils import validate_pdf_and_return_filePath
from document.tasks import process_document



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_document(request):

    pdf = request.FILES.get('file')

    # validate, save file to S3, get file path
    pdfFile = validate_pdf_and_return_filePath(pdf)
    if not pdfFile['file_path']:
        return Response({'errors':pdfFile['errors']}, status=status.HTTP_400_BAD_REQUEST)


# Future Fix:- may inconsistent behaviour(due to system failure) b/w aws doc saving, (document,job creation)
    #Create document object
    with transaction.atomic():
        document = Document.objects.create(
            user=request.user,
            title=pdf.name[:30],
            s3_key=pdfFile['file_path'],
            file_size=pdf.size
        )
        #create job
        job = ProcessingJob.objects.create(document=document)

    # push task to celery
    process_document.delay()

    response = {
        "Status":"Pdf received and job created",
        "job_id":job.id
    }

    #return
    return Response({"info":response}, status=status.HTTP_202_ACCEPTED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def jobStatus(request, id):

    job = get_object_or_404(
        ProcessingJob.objects.select_related("document"),
        id=id,
        document__user=request.user
    )
    serializer = JobSerializer(job)

    return Response(serializer.data, status=status.HTTP_200_OK)




