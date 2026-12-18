from fastapi import APIRouter, File, UploadFile
from fastapi.responses import FileResponse

from app.controllers import documents_controller

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    return await documents_controller.upload_document(file)


@router.get("")
def list_documents() -> dict:
    return documents_controller.list_documents()


@router.delete("/{document_code}")
def delete_document(document_code: str) -> dict:
    return documents_controller.delete_document(document_code)


@router.post("/{document_code}/{revision_number}/reprocess")
def reprocess_document(document_code: str, revision_number: str) -> dict:
    return documents_controller.reprocess_document(document_code, revision_number)


@router.get("/{document_code}/{revision_number}/pdf")
def document_pdf(document_code: str, revision_number: str) -> FileResponse:
    return documents_controller.document_pdf(document_code, revision_number)
