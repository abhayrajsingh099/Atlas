import pymupdf
import os
from google import genai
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
        job.status = "P"
        job.save(update_fields=["status"])

        pdf_path = job.document.s3_key

        full_text = ""
        with default_storage.open(pdf_path, mode="rb") as pdf:
            pdf_bytes = pdf.read() # load all bytes of a pdf good for now small Pdf's

        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            full_text += page.get_text()
        doc.close()

        chunks = chunkText(full_text)

        embeddings = generate_embeddings(chunks)

        if len(chunks) != len(embeddings):
            raise Exception("Embedding count mismatch")

        document_chunks = []
        for i, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            document_chunks.append(
                DocumentChunk(
                    document=job.document,
                    content=chunk,
                    page_number=1,
                    chunk_number=i,
                    embedding=embedding
                )
            )

        DocumentChunk.objects.bulk_create(
            document_chunks
        )


        job.status = "S"
        job.save(update_fields=["status"])
    except Exception as e:
        job.status = "F"
        job.error = str(e)
        job.save(update_fields=["status"])
        return "Failed"

    return "Success"

def chunkText(text: str):
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i:i+500] if i == 0 else text[i-100:i+500])
        i += 500
    return chunks

def generate_embeddings(chunks: list[str]):
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )
    response = client.models.embed_content(
        model="models/gemini-embedding-2",
        contents=[
            {"parts": [{"text": chunk}]}
            for chunk in chunks
        ]
    )

    return [
        embedding.values
        for embedding in response.embeddings
    ]

