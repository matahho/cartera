from django.utils.translation import gettext_lazy as _
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin
from receivables.models import ReceivableTypeChoice
from core.utils.jalali import jalali_date
from dateutil import parser


class ReceivablePDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_portrait.html'
    table_title = _('Receivable')

    def _get_headers(self) -> list:
        return [
            _('Symbol'),
            _('Datetime'),
            _('Type'),
            _('Amount Per Share'),
            _('Share Count'),
            _('Amount'),
            _('Checkout Datetime'),
            _('Is CheckedOut'),
        ]

    def get_title(self):
        title = _('Receivable-Export')

        if not self._data:
            return title

        min_date = min(self._data, key=lambda x: x['datetime'])['datetime']
        max_date = max(self._data, key=lambda x: x['datetime'])['datetime']

        min_jalali_date = jalali_date(parser.isoparse(min_date).date()).replace(
            '-', '/'
        )
        max_jalali_date = jalali_date(parser.isoparse(max_date).date()).replace(
            '-', '/'
        )

        return _(
            'Receivable-Export-from-{min_jalali_date}-to-{max_jalali_date}'
        ).format(
            min_jalali_date=min_jalali_date,
            max_jalali_date=max_jalali_date,
        )

    def _get_formatted_row(self, data_row):
        datetime_obj = parser.isoparse(data_row['datetime'])
        date_only = datetime_obj.date()

        return [
            data_row['security']['symbol'],
            jalali_date(date_only).replace('-', '/'),
            _(ReceivableTypeChoice(data_row['type']).label),
            '{:,}'.format(data_row['amount_per_share']),
            '{:,}'.format(data_row['share_count']),
            '{:,}'.format(data_row['amount']),
            str(data_row['checkout_datetime'] or '-'),
            'بله' if data_row['is_checked_out'] else 'خیر',
        ]
