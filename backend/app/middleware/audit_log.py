import json
import time
from typing import Optional

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.db import AsyncSessionLocal
from app.crud.audit_log import audit_log_crud
from app.schemas.audit_log import AuditLogCreate


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # 尝试读取 body（排除 GET/HEAD/OPTIONS/DELETE）
        body_bytes = b""
        if request.method not in ("GET", "HEAD", "OPTIONS", "DELETE"):
            try:
                body_bytes = await request.body()
                # 重建 request 使 body 可再次读取
                async def receive():
                    return {"type": "http.request", "body": body_bytes}
                request = Request(request.scope, receive)
            except Exception:
                pass

        response = await call_next(request)
        duration = int((time.time() - start_time) * 1000)

        # 排除静态资源和健康检查
        path = request.url.path
        if path.startswith("/static") or path in ("/favicon.ico", "/health"):
            return response

        # 解析参数
        params_dict: Optional[dict] = None
        if body_bytes:
            try:
                params_dict = json.loads(body_bytes)
            except Exception:
                params_dict = {"raw": body_bytes.decode("utf-8", errors="replace")[:1000]}

        query_params = dict(request.query_params)
        if query_params:
            if params_dict is None:
                params_dict = {}
            if isinstance(params_dict, dict):
                params_dict["query"] = query_params

        params_str: Optional[str] = None
        if params_dict:
            try:
                params_str = json.dumps(params_dict, ensure_ascii=False, default=str)[:2000]
            except Exception:
                pass

        user_id = getattr(request.state, "user_id", None)

        path_parts = [p for p in path.strip("/").split("/") if p]
        module = path_parts[1] if len(path_parts) >= 2 else (path_parts[0] if path_parts else "")

        operation = getattr(request.state, "operation", f"{request.method} {path}")
        result = "SUCCESS" if response.status_code < 400 else "FAIL"
        ip = request.client.host if request.client else None

        log_data = AuditLogCreate(
            user_id=user_id,
            operation=operation,
            module=module,
            request_url=str(request.url),
            request_method=request.method,
            ip=ip,
            params=params_str,
            result=result,
            duration=duration,
        )

        try:
            session_factory = getattr(request.app.state, "audit_log_session_factory", AsyncSessionLocal)
            async with session_factory() as db:
                await audit_log_crud.create(db, obj_in=log_data)
        except Exception:
            pass

        return response
