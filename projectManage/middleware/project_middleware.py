class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.exempt_urls = [
            "/login/",
            "/admin/",
            "/static/",
            "/portfolio/",
        ]

    def __call__(self, request):
        path = request.path

        # 放行白名单
        if any(path.startswith(url) for url in self.exempt_urls):
            return self.get_response(request)

        # 未登录拦截
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            return redirect(f"/login/?next={path}")

        return self.get_response(request)
