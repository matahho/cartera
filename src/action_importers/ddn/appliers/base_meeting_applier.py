from datetime import datetime
from typing import List
import requests
from django.conf import settings
from django.db import transaction
from action_importers.ddn.exceptions import DDNCoreAPIError
from action_importers.ddn.models import DDNImportRequest
from actions.buys.models import Buy
from actions.models import BaseAction, ActorChoice
from actions.sales.models import Sale
from securities.models import Security


class BaseMeetingApplier:
    url = None
    create_meeting_actions_static_function = None
    sort_field = None

    def __init__(self, ddn_import_request: DDNImportRequest):
        self.ddn_import_request = ddn_import_request

    def _find_start_date(self):
        first_trade = (
            BaseAction.objects.filter(tracing_number=self.ddn_import_request.uuid)
            .order_by('datetime')
            .first()
        )
        return first_trade.datetime.date() if first_trade else None

    def _find_imported_securities(self):
        imported_buys_securities = set(
            Buy.objects.filter(tracing_number=self.ddn_import_request.uuid)
            .distinct('security')
            .order_by('security_id')
            .values_list('security_id', flat=True)
        )
        imported_sales_securities = set(
            Sale.objects.filter(tracing_number=self.ddn_import_request.uuid)
            .distinct('security')
            .order_by('security_id')
            .values_list('security_id', flat=True)
        )
        traded_securities_ids = imported_buys_securities.union(
            imported_sales_securities
        )

        return Security.objects.filter(id__in=traded_securities_ids)

    def _get_meetings_from_core_api(
        self, start_date: datetime.date, list_of_securities: List[Security]
    ):
        response = requests.post(
            self.url,
            headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
            data={
                'security_ids': [sec.enigma_id for sec in list_of_securities],
                'date': start_date,
            },
        )
        response.raise_for_status()
        return response.json().get('data')

    def _get_meetings_data(self):
        start_date = self._find_start_date()
        try:
            response = self._get_meetings_from_core_api(
                start_date, self._find_imported_securities()
            )
            sorted_data = sorted(
                response,
                key=lambda x: datetime.strptime(
                    x[self.sort_field], settings.DATE_STR_FORMAT
                ),
            )
            return sorted_data
        except Exception as e:
            raise DDNCoreAPIError from e

    def execute(self):
        all_meetings_data = self._get_meetings_data()
        with transaction.atomic():
            for meeting_data in all_meetings_data:
                self.create_meeting_actions_static_function(
                    meeting_data,
                    portfolio_qs=[self.ddn_import_request.portfolio],
                    tracing_number=self.ddn_import_request.uuid,
                    actor=ActorChoice.DDN_IMPORTER,
                )
