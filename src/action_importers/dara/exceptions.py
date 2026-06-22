from django.utils.translation import gettext_lazy as _

from action_importers.exceptions import ImporterRowError


class DaraInvalidTotalPaidError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid total paid.')
        super().__init__(self.message)


class DaraInvalidSecurityDepositVolumeError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid security deposit volume.')
        super().__init__(self.message)
