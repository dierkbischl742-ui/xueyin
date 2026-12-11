# -*- coding: utf-8 -*-
"""HTTP 路由：给前端面板提供「实时提示词预览」。

面板不做逻辑复制，一律调 build_prompt()，保证 UI 预览与节点执行结果完全一致。
"""

try:  # 只在 ComfyUI 运行时存在
    from aiohttp import web
    from server import PromptServer
except Exception:  # pragma: no cover - 离线环境
    web = None
    PromptServer = None

try:
    from .builder import generate as build_prompt
except ImportError:  # pragma: no cover
    from builder import generate as build_prompt


def register():
    """注册 /guofeng_bodypaint/compose；ComfyUI 不在时静默跳过。"""
    if PromptServer is None or not getattr(PromptServer, "instance", None):
        return False
    routes = PromptServer.instance.routes

    @routes.post("/guofeng_bodypaint/compose")
    async def _compose(request):  # noqa: ANN001
        try:
            payload = await request.json()
        except Exception:
            payload = {}
        values = payload.get("values") if isinstance(payload, dict) else None
        try:
            positive, fragment, negative, info = build_prompt(values or {})
        except Exception as err:  # 面板预览失败不应打断前端
            return web.json_response({"ok": False, "error": str(err)}, status=200)
        return web.json_response({
            "ok": True,
            "positive": positive,
            "fragment": fragment,
            "negative": negative,
            "info": info,
        })

    return True
