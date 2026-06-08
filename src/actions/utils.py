import datetime
import zoneinfo

from actions.models import ActionTypeChoice


def get_default_time_of_action_type(action_type: ActionTypeChoice):
    ACTION_DEFAULT_TIME = {
        ActionTypeChoice.DEPOSIT: datetime.time(
            hour=7, minute=0, second=0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
        ),
        ActionTypeChoice.BUY: datetime.time(
            hour=8, minute=0, second=0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
        ),
        ActionTypeChoice.SALE: datetime.time(
            hour=12, minute=0, second=0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
        ),
        ActionTypeChoice.OPTION_SETTLEMENT: datetime.time(
            hour=12, minute=0, second=0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
        ),
    }
    return ACTION_DEFAULT_TIME.get(
        action_type,
        datetime.time(
            hour=12, minute=0, second=0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
        ),
    )
