import uuid
from fastapi import APIRouter
from backend.app.crud.audit_logs import get_audit_logs, get_audit_logs_by_action, get_audit_logs_by_user
from backend.app.database.dependencies import db_session_dep
from backend.app.schemas.audit_logs import AuditLogResponse
from backend.dependencies.auth import AdminUserDep

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])

@router.get("/", response_model=list[AuditLogResponse])
async def list_audit_logs(db: db_session_dep, current_user: AdminUserDep):
    return await get_audit_logs(db=db)

@router.get("/user/{user_uuid}", response_model=list[AuditLogResponse])
async def list_user_audit_logs(user_uuid: uuid.UUID, db: db_session_dep, current_user: AdminUserDep):
    return await get_audit_logs_by_user(db=db, user_uuid=user_uuid)

@router.get("/action/{action}", response_model=list[AuditLogResponse])
async def list_action_audit_logs(action: str, db: db_session_dep, current_user: AdminUserDep):
    return await get_audit_logs_by_action(db=db, action=action)
