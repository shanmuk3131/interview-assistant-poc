import os
import re
from pypdf import PdfReader


def split_text(text, chunk_size=700, overlap=150):
    chunks = []

    start = 0
    while start < len(text):
        end = start + chunk_size

        if end < len(text):
            last_space = text.rfind(" ", start, end)
            if last_space != -1:
                end = last_space

        chunk = text[start:end].strip()
        chunks.append(chunk)

        start = end - overlap

    return chunks


def read_pdfs(file_paths):
    documents = []

    for path in file_paths:
        reader = PdfReader(path)
        filename = os.path.basename(path)

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text and text.strip():
                clean_text = re.sub(r"\s+", " ", text).strip()

                chunks = split_text(clean_text)

                for chunk in chunks:
                    documents.append({
                        "text": chunk,
                        "source": filename,
                        "page": page_number
                    })

    print(f"Loaded {len(documents)} chunks from PDFs.")
    # print(documents)
    return documents