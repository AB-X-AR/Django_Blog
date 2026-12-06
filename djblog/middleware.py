import time
from django.core.cache import cache
from django.http import HttpResponse

class LoginRateLimitMiddleware:
    """
    Middleware to rate limit requests to login and admin authentication endpoints.
    Protects against brute-force password guessing and credential stuffing.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Target login POST requests to root blog login (/), /todo/login/, or /admin/
        if request.method == 'POST' and (
            request.path == '/'
            or 'login' in request.path
            or request.path.startswith('/admin/')
        ):
            ip = self.get_client_ip(request)
            username = (request.POST.get('username') or '').strip().lower()

            MAX_ATTEMPTS = 5
            TIMEOUT_SECONDS = 300  # 5 minutes lockout

            ip_key = f"login_attempts_ip_{ip}"
            ip_attempts = cache.get(ip_key, 0)

            user_key = f"login_attempts_user_{username}" if username else None
            user_attempts = cache.get(user_key, 0) if user_key else 0

            if ip_attempts >= MAX_ATTEMPTS or user_attempts >= MAX_ATTEMPTS:
                return HttpResponse(
                    "Too many login attempts. Please wait 5 minutes before trying again.",
                    status=429
                )

            # Record attempt
            cache.set(ip_key, ip_attempts + 1, TIMEOUT_SECONDS)
            if user_key:
                cache.set(user_key, user_attempts + 1, TIMEOUT_SECONDS)

        return self.get_response(request)

    def get_client_ip(self, request):
        # Prefer proxy-set X-Real-IP or rightmost X-Forwarded-For entry to prevent spoofing.
        real_ip = request.META.get('HTTP_X_REAL_IP')
        if real_ip:
            return real_ip.strip()
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[-1].strip()
        return request.META.get('REMOTE_ADDR', '')
