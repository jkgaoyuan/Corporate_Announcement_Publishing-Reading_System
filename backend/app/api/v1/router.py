from fastapi import APIRouter

from app.api.v1 import auth, users, roles, departments, categories, announcements, read_records, attachments, comments, audit_logs, statistics, exports

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(categories.router, prefix="/categories", tags=["categories"])
api_router.include_router(announcements.router, prefix="/announcements", tags=["announcements"])
api_router.include_router(comments.router, prefix="", tags=["comments"])
api_router.include_router(attachments.router, prefix="/attachments", tags=["attachments"])
api_router.include_router(read_records.router, prefix="/read-records", tags=["read-records"])
api_router.include_router(audit_logs.router, prefix="/audit-logs", tags=["audit-logs"])
api_router.include_router(statistics.router, prefix="/statistics", tags=["statistics"])
api_router.include_router(exports.router, prefix="/exports", tags=["exports"])
