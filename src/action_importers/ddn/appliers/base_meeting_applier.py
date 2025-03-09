from datetime import datetime
from typing import List

import requests
from django.conf import settings
from django.db import transaction
from requests import HTTPError

from action_importers.exceptions import ImporterCoreAPIError
from securities.models import Security


class BaseMeetingApplier:
    url = None
    create_meeting_actions_static_function = None
    sort_field = None

    def __init__(
        self, portfolio, securities: list[Security], start_date, tracing_number, actor
    ):
        self.securities = securities
        self.start_date = start_date
        self.portfolio = portfolio
        self.tracing_number = tracing_number
        self.actor = actor

    def _get_meetings_from_core_api(
        self, start_date: datetime.date, list_of_securities: List[Security]
    ):
        response = requests.post(
            self.url,
            headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
            data={
                'security_ids': [sec.enigma_id for sec in list_of_securities],
                'start_date': start_date,
            },
        )
        try:
            response.raise_for_status()
        except HTTPError as e:
            raise HTTPError(str(e) + ' - ' + e.response.text, response=response)
        return response.json().get('data')

    def _get_meetings_data(self):
        try:
            response = self._get_meetings_from_core_api(
                self.start_date, self.securities
            )
        except Exception as e:
            raise ImporterCoreAPIError from e
        response = filter(
            lambda x: datetime.strptime(
                x[self.sort_field], settings.DATE_STR_FORMAT
            ).date()
            >= self.start_date,
            response,
        )
        sorted_data = sorted(
            response,
            key=lambda x: datetime.strptime(
                x[self.sort_field], settings.DATE_STR_FORMAT
            ),
        )
        return sorted_data

    def apply(self):
        all_meetings_data = self._get_meetings_data()
        with transaction.atomic():
            for meeting_data in all_meetings_data:
                self.create_meeting_actions_static_function(
                    meeting_data,
                    portfolio_qs=[self.portfolio],
                    tracing_number=self.tracing_number,
                    actor=self.actor,
                )
