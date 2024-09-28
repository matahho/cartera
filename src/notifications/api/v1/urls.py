from core.routers import NoPutRouter
from notifications.api.v1.views import (
    NotificationViewSet,
)

app_name = 'v1.notifications'
router = NoPutRouter()

router.register('', NotificationViewSet, 'notifications')
urlpatterns = router.urls
