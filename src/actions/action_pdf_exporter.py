from dateutil import parser
from actions.models import ActionTypeChoice
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin
from core.utils.jalali import jalali_datetime, jalali_date
from datetime import datetime
from django.utils.translation import gettext_lazy as _


class ActionPDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_landscape.html'
    table_title = _('Actions')
    title = _('Action-Export')

    def _get_headers(self) -> list:
        return [
            _('Action Type'),
            _('Description'),
            _('Datetime'),
            _('Debtor'),
            _('Creditor'),
            _('Remaining Balance'),
        ]

    def _get_formatted_row(self, data_row):
        datetime_obj = parser.isoparse(data_row['datetime'])

        return [
            str(ActionTypeChoice(data_row['action_type']).label),
            data_row['description'],
            jalali_datetime(datetime_obj),
            abs(data_row['balance_change']) if data_row['balance_change'] < 0 else 0,
            data_row['balance_change'] if data_row['balance_change'] > 0 else 0,
            data_row['remaining_balance'],
        ]

    def _get_pdf_options(self) -> dict:
        return {
            'format': 'A4',
            'landscape': True,
            'scale': 1,
            'print_background': True,
        }

    def get_title(self):
        title = _('Action-Export')

        if not self._data:
            return title

        min_date = min(self._data, key=lambda x: x['datetime'])['datetime']
        max_date = max(self._data, key=lambda x: x['datetime'])['datetime']

        min_jalali_date = jalali_date(
            datetime.strptime(min_date, '%Y-%m-%dT%H:%M:%SZ').date()
        )
        max_jalali_date = jalali_date(
            datetime.strptime(max_date, '%Y-%m-%dT%H:%M:%SZ').date()
        )

        return _(
            'Action-Export-from-({min_jalali_date})-to-({max_jalali_date})'
        ).format(
            min_jalali_date=min_jalali_date,
            max_jalali_date=max_jalali_date,
        )
