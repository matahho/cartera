from django.conf import settings
from action_importers.meeting_appliers.base_meeting_applier import (
    BaseMeetingApplier,
)
from actions.dps.utils import create_dps_for_respective_portfolios


class DPSApplier(BaseMeetingApplier):
    url = (
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
        f'{settings.DPS_OF_SELECT_SECURITIES_URL_POSTFIX}/'
    )
    create_meeting_actions_static_function = staticmethod(
        create_dps_for_respective_portfolios
    )
    sort_field = 'decision_date'
