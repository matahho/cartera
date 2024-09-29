from django.conf import settings
from action_importers.ddn.appliers.base_meeting_applier import BaseMeetingApplier
from actions.capital_raise.consumers.capital_raise import (
    create_capital_raise_for_respective_portfolios,
)


class CapitalRaiseApplier(BaseMeetingApplier):
    url = (
        f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
        f'{settings.CAPITAL_RAISES_OF_SELECT_SECURITIES_URL_POSTFIX}/'
    )
    create_meeting_actions_static_function = staticmethod(
        create_capital_raise_for_respective_portfolios
    )
    sort_field = 'decision_date'
