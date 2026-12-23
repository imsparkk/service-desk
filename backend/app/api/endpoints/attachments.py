import mimetypes
import uuid
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from backend.app.core.config import settings
from backend.app.crud.attachments import create_attachment, delete_attachment, get_attachment_by_id, get_attachments_by_ticket
from backend.app.crud.tickets import get_ticket_by_id
from backend.app.database.dependencies import db_session_dep
from backend.app.models.attachments import AttachmentsORM
from backend.app.models.enums import UserRole
from backend.app.schemas.attachments import AttachmentResponse
from backend.dependencies.auth import CurrentUserDep

router = APIRouter(prefix="/attachments", tags=["Attachments"])
MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf", "text/plain", "application/zip", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
UPLOAD_DIR = Path(settings.UPLOAD_DIR).resolve()

def _allowed(ticket, user):
    return user.role == UserRole.ADMIN or ticket.author_uuid == user.user_uuid or (user.role == UserRole.PERFORMER and ticket.performer_uuid == user.user_uuid)

async def _read_limited(file: UploadFile) -> bytes:
    chunks = []
    total = 0
    while chunk := await file.read(1024 * 1024):
        total += len(chunk)
        if total > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File exceeds 10 MB limit")
        chunks.append(chunk)
    if total == 0:
        raise HTTPException(status_code=400, detail="Empty file")
    return b"".join(chunks)

@router.post("/tickets/{ticket_uuid}", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep, file: UploadFile = File(...)):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if not _allowed(ticket, current_user):
        raise HTTPException(status_code=403, detail="Access denied")
    mime_type = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "application/octet-stream"
    if mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="File type is not allowed")
    content = await _read_limited(file)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}{Path(file.filename or 'file').suffix[:16]}"
    path = (UPLOAD_DIR / stored_name).resolve()
    if path.parent != UPLOAD_DIR:
        raise HTTPException(status_code=400, detail="Invalid filename")
    path.write_bytes(content)
    attachment = AttachmentsORM(file_name=Path(file.filename or "file").name[:255], file_path=str(path), file_size=len(content), mime_type=mime_type, ticket_uuid=ticket_uuid, author_uuid=current_user.user_uuid)
    try:
        return await create_attachment(db=db, attachment=attachment)
    except Exception:
        path.unlink(missing_ok=True)
        await db.rollback()
        raise

@router.get("/tickets/{ticket_uuid}", response_model=list[AttachmentResponse])
async def list_ticket_attachments(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if not _allowed(ticket, current_user):
        raise HTTPException(status_code=403, detail="Access denied")
    return await get_attachments_by_ticket(db=db, ticket_uuid=ticket_uuid)

@router.get("/{attachment_uuid}")
async def download_attachment(attachment_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    attachment = await get_attachment_by_id(db=db, attachment_uuid=attachment_uuid)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    ticket = await get_ticket_by_id(db=db, ticket_uuid=attachment.ticket_uuid)
    if ticket is None or not _allowed(ticket, current_user):
        raise HTTPException(status_code=403, detail="Access denied")
    path = Path(attachment.file_path).resolve()
    if path.parent != UPLOAD_DIR or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, media_type=attachment.mime_type, filename=attachment.file_name)

@router.delete("/{attachment_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_attachment(attachment_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    attachment = await get_attachment_by_id(db=db, attachment_uuid=attachment_uuid)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    ticket = await get_ticket_by_id(db=db, ticket_uuid=attachment.ticket_uuid)
    if ticket is None or not (current_user.role == UserRole.ADMIN or attachment.author_uuid == current_user.user_uuid):
        raise HTTPException(status_code=403, detail="Access denied")
    path = Path(attachment.file_path).resolve()
    await delete_attachment(db=db, attachment_uuid=attachment_uuid)
    if path.parent == UPLOAD_DIR:
        path.unlink(missing_ok=True)
