"""src URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from core.admin import pm_admin_site, superuser_admin_site
from core.probe_views import readiness_probe

api_v1_urlpatterns = [
    path('portfolios/', include('portfolios.api.v1.urls', namespace='portfolios')),
    path('accounts/', include('accounts.api.v1.urls', namespace='accounts')),
    path('commissions/', include('commissions.api.v1.urls', namespace='commissions')),
    path('brokers/', include('brokers.api.v1.urls', namespace='brokers')),
]

urlpatterns = [
    path('health/ready/', readiness_probe),
    path('api/v1/', include(api_v1_urlpatterns)),
    path('admin/', superuser_admin_site.urls),
    path('pm-admin/', pm_admin_site.urls),
]

urlpatterns.extend(
    [
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
        path('ledger/', include('accounting.urls', namespace='accounting')),
        path(
            'api/schema/swagger-ui/',
            SpectacularSwaggerView.as_view(url_name='schema'),
            name='swagger-ui',
        ),
    ]
)

if settings.DEBUG:
    try:
        import debug_toolbar

        urlpatterns.append(path('__debug__/', include(debug_toolbar.urls)))

        if hasattr(settings, 'MEDIA_ROOT') and hasattr(settings, 'MEDIA_URL'):
            from django.conf.urls.static import static

            urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    except ModuleNotFoundError:
        pass


if settings.SILK_ENABLE:
    urlpatterns.append(path('silk/', include('silk.urls', namespace='silk')))
