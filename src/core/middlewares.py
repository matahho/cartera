from django.utils import translation


class AdminEnglishMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/') or request.path.startswith('/pm-admin/'):
            with translation.override('en'):
                response = self.get_response(request)
        else:
            response = self.get_response(request)
        return response
