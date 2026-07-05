import hashlib
import uuid
from io import BytesIO
from typing import BinaryIO

import pypdf
from docx import Document as DocxDocument
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document, DocumentStatus, Chunk
from app.services.llm import embed_text


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = pypdf.PdfReader(BytesIO(file_bytes))
    text = ""
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        text += f"\n--- Page {i + 1} ---\n{page_text}"
    return text


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = DocxDocument(BytesIO(file_bytes))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return text


def extract_text(file_bytes: bytes, filename: str) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif lower.endswith(".docx") or lower.endswith(".doc"):
        return extract_text_from_docx(file_bytes)
    else:
        return file_bytes.decode("utf-8", errors="replace")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        if end >= len(words):
            break
        start = end - overlap
    return chunks


async def ingest_document(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    filename: str,
    file_bytes: bytes,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> Document:
    content_hash = hashlib.sha256(file_bytes).hexdigest()

    existing = await session.execute(
        select(Document).where(
            Document.workspace_id == workspace_id,
            Document.content_hash == content_hash,
        )
    )
    existing_doc = existing.scalar_one_or_none()
    if existing_doc:
        return existing_doc

    doc = Document(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        filename=filename,
        content_hash=content_hash,
        status=DocumentStatus.pending,
    )
    session.add(doc)
    await session.flush()

    try:
        text = extract_text(file_bytes, filename)
        raw_chunks = chunk_text(text, chunk_size, chunk_overlap)

        doc.status = DocumentStatus.chunked
        await session.flush()

        for idx, chunk_text_content in enumerate(raw_chunks):
            embedding = await embed_text(
                chunk_text_content,
                task_type="RETRIEVAL_DOCUMENT",
            )
            chunk = Chunk(
                id=uuid.uuid4(),
                document_id=doc.id,
                workspace_id=workspace_id,
                content=chunk_text_content,
                chunk_index=idx,
                embedding=embedding,
                meta={"source_doc_name": filename, "chunk_index": idx},
            )
            session.add(chunk)

        doc.status = DocumentStatus.embedded
        await session.flush()
    except Exception as e:
        doc.status = DocumentStatus.failed
        await session.flush()
        raise e

    return doc
