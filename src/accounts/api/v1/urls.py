from django.urls import path

from accounts.api.v1.views import CheckAuth

app_name = 'v1.accounts'

urlpatterns = [path('check-auth/', CheckAuth.as_view(), name='check-auth')]
