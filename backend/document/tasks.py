import pymupdf
from celery import shared_task

from django.core.files.storage import default_storage

from document.models import ProcessingJob, Document, DocumentChunk

# celery -A core worker -l info --pool=solo
@shared_task
def process_document(job_id):
    try: # one query both retrived (doc, job)
        job = ProcessingJob.objects.select_related(
            "document"
        ).get(id=job_id)
    except ProcessingJob.DoesNotExist:
        return "Job Not Found"

    try:
        # FF:- add "in progress" in model
        job.status = "Q"
        job.save()

        pdf_path = job.document.s3_key

        full_text = ""
        with default_storage.open(pdf_path, mode="rb") as pdf:
            pdf_bytes = pdf.read() # load all bytes of a pdf good for now small Pdf's

        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            full_text += page.get_text()
        doc.close()

        chunkText(full_text, job.document)

        job.status = "S"
        job.save()
    except Exception as e:
        job.status = "F"
        job.error = str(e)
        job.save()
        return "Failed"

    return "Success"

def chunkText(fullText, document):
    i = 0
    chunkNumber = 1
    while i < len(fullText):
        chunk = fullText[i:i+500] if i == 0 else fullText[i-100:i+500]
        i += 500

        #FFix: document object creation can be batch Insertion as well to reduce no. of queries
        DocumentChunk.objects.create(
            document=document,
            content=chunk,
            page_number=0,
            chunk_number=chunkNumber,
        )
        chunkNumber += 1

