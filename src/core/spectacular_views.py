from drf_spectacular.views import SpectacularSwaggerView


class LocalStaticSpectacularSwaggerView(SpectacularSwaggerView):
    @staticmethod
    def _swagger_ui_resource(filename):
        return f'/static/swagger/{filename}'
