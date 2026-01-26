from core.routers import NoPutRouter

from actions.receivable_transfers.api.v1.views import ReceivableTransferViewSet

app_name = 'v1.receivable_transfers'

router = NoPutRouter()

router.register('', ReceivableTransferViewSet, 'receivable_transfers')

urlpatterns = router.urls
