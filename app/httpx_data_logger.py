import os
import logging
import httpx

logger = logging.getLogger("httpx_global_logger")

_original_sync_send = httpx.Client.send
_original_async_send = httpx.AsyncClient.send

def _extract_body(content: bytes) -> str:
    if not content:
        return "<empty>"
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return f"<binary data: {len(content)} bytes>"

def _logged_sync_send(self, request, **kwargs):
    logger.info(f"=== [SYNC REQ] {request.method} {request.url} ===\n{_extract_body(request.content)}")
    response = _original_sync_send(self, request, **kwargs)
    response.read() 
    logger.info(f"=== [SYNC RESP] {response.status_code} ===\n{_extract_body(response.content)}")
    return response

async def _logged_async_send(self, request, **kwargs):
    logger.info(f"=== [ASYNC REQ] {request.method} {request.url} ===\n{_extract_body(request.content)}")
    response = await _original_async_send(self, request, **kwargs)
    await response.aread()
    logger.info(f"=== [ASYNC RESP] {response.status_code} ===\n{_extract_body(response.content)}")
    return response

def init_http_logging():
    """export HTTPX_LOG_BODY=true"""
    enabled = os.getenv("HTTPX_LOG_BODY", "false").lower() == "true"
    
    if enabled:
        logger.info("HTTPX Body Logging is ENABLED via environment variable.")
        httpx.Client.send = _logged_sync_send
        httpx.AsyncClient.send = _logged_async_send
    else:
        logger.info("HTTPX Body Logging is DISABLED.")
