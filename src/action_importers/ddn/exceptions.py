from django.utils.translation import gettext_lazy as _

from action_importers.exceptions import ImporterRowError


class DDNRowTradeTypeError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid action type.')
        super().__init__(self.message)


class DDNRowDuplicationWarning(ImporterRowError):
    def __init__(self, csd_transaction_id):
        self.message = _(
            'Duplicate Action Found Based On CSD Transaction ID: {csd_transaction_id}.'
        ).format(csd_transaction_id=csd_transaction_id)
        super().__init__(self.message)
