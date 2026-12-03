"""Content-Security-Policy: запрещает выполнение чужих/встроенных скриптов (доп. защита от XSS)."""

CSP = (
    "default-src 'self'; "
    "img-src 'self' data:; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "   # style.css импортирует Google Fonts
    "font-src 'self' https://fonts.gstatic.com; "
    "script-src 'self'; "
    "frame-ancestors 'none'; "
    "form-action 'self'"
)


class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # Стандартную админку Django не трогаем, чтобы не ломать её интерфейс
        if not request.path.startswith("/admin/"):
            response.headers.setdefault("Content-Security-Policy", CSP)
        return response
