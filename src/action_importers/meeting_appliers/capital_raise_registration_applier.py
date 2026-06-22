from django.conf import settings
from action_importers.meeting_appliers.base_meeting_applier import (
    BaseMeetingApplier,
)
from actions.capital_raise.utils import (
    create_capital_raise_registration_for_respective_portfolios,
)


class CapitalRaiseRegistrationApplier(BaseMeetingApplier):
    url = (
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
        f'{settings.CAPITAL_RAISE_REGISTRATIONS_OF_SELECT_SECURITIES_URL_POSTFIX}/'
    )
    create_meeting_actions_static_function = staticmethod(
        create_capital_raise_registration_for_respective_portfolios
    )
    sort_field = 'registration_date'
