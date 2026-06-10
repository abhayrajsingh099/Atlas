import time, uuid
from django.core.files.storage import default_storage


# FFix: S3 upload latency is high
def validate_pdf_and_return_filePath(pdf_file) -> dict:
    info = {'file_path':'', 'errors':''}

    if not pdf_file:
        info['errors'] = 'no pdf file received'
    elif not pdf_file.name.lower().endswith(".pdf"):
        info['errors'] = 'Uploaded file is not a pdf'
    if info['errors'] != '':
        return info

    filename = pdf_file.name
    file_path = f'{time.strftime("%Y-%m-%d")}/{uuid.uuid4()}-{filename}'
    relative_path = default_storage.save(f'pdf_files/{file_path}', pdf_file)
    info['file_path'] = relative_path

    return info
