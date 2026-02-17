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
from django.contrib import admin
from django.http import HttpResponse
from django.template.loader import get_template
from django.urls import path, include
from django.views.decorators.http import require_safe
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from core.admin import market_admin_site


@require_safe  # only GET allowed
def debug_html_template(request):
    context = {
        'title': 'یه تایتل الکی',
        'table_title': 'تایتل جدول',
        'headers': ['هدر۱', 'هدر۲'],
        'data': [['داده ۱', 'داده ۲'], ['داده ۳', 'داده ۴']],
    }
    template = get_template('pdf_exports/table_report_portrait.html')
    # template = get_template('pdf_exports/table_report_landscape.html')
    html = template.render(context, request)
    return HttpResponse(html)


api_v1_urlpatterns = [
    path('portfolios/', include('portfolios.api.v1.urls', namespace='portfolios')),
    path('accounts/', include('accounts.api.v1.urls', namespace='accounts')),
    path('commissions/', include('commissions.api.v1.urls', namespace='commissions')),
]

urlpatterns = [
    path('x/', debug_html_template),
    path('api/v1/', include(api_v1_urlpatterns)),
    path('admin/', admin.site.urls),
    path('captcha/', include('captcha.urls')),
    path('market-admin/', market_admin_site.urls),
]

urlpatterns.extend(
    [
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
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
