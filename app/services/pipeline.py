from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Batch, DocStatus, Document
from app.ingestion.storage import get_storage, raw_path, sha256_bytes





def ingest_file(session: Session, batch: Batch, filename: str, data: bytes) -> tuple[Document, bool]:
    """Save the file and register it. Returns (document, is_new). A file seen before
    returns the existing document and creates no work (dedupe layer 1)."""

    file_hash = sha256_bytes(data)
    existing = session.scalars(select(Document).where(Document.file_hash == file_hash)).first()

    if existing:
        return existing, False
    
    path = get_storage().put(raw_path(file_hash, filename), data)
    doc = Document(batch_id=batch.id, file_hash=file_hash, filename=filename, storage_path=path,
                   status=DocStatus.queued)
    
    session.add(doc)
    
    try:
        session.flush()
    except IntegrityError:  # a concurrent upload of the same bytes won the race
        session.rollback()
        return session.scalars(select(Document).where(Document.file_hash == file_hash)).one(), False
    return doc, True
