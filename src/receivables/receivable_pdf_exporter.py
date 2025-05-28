from datetime import datetime
from django.utils.translation import gettext_lazy as _
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin
from receivables.models import ReceivableTypeChoice
from core.utils.jalali import jalali_date
from core.settings.base import DATE_STR_FORMAT


class ReceivablePDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_portrait.html'

    def __init__(self, serialized_data: list, start_date=None, end_date=None):
        self.start_date = start_date
        self.end_date = end_date
        super().__init__(serialized_data)

    def _get_headers(self) -> list:
        return [
            _('symbol'),
            _('datetime'),
            _('type'),
            _('amount_per_share'),
            _('share_count'),
            _('amount'),
            _('checkout_datetime'),
            _('is_checked_out'),
        ]

    def get_title(self):
        title = 'Receivable-Export'

        if self.start_date:
            title += '-from-{start_date})'.format(
                start_date=jalali_date(
                    datetime.strptime(self.start_date, DATE_STR_FORMAT)
                )
            )

        if self.end_date:
            title += '-to-{end_date})'.format(
                end_date=jalali_date(datetime.strptime(self.end_date, DATE_STR_FORMAT))
            )

        return _(title)

    def _get_formatted_row(self, data_row):
        datetime_obj = datetime.strptime(data_row['datetime'], '%Y-%m-%dT%H:%M:%SZ')
        date_only = datetime_obj.date()

        return [
            data_row['security']['symbol'],
            jalali_date(date_only),
            str(_(ReceivableTypeChoice(data_row['type']).label)),
            data_row['amount_per_share'],
            data_row['share_count'],
            data_row['amount'],
            str(data_row['checkout_datetime'] or '-'),
            'بله' if data_row['is_checked_out'] else 'خیر',
        ]

    def get_context(self) -> dict:
        context = super().get_context()
        context.update(
            {
                'title': self.get_title(),
                'base_url': self.get_base_url(),
                'table_title': _('Receivables'),
            }
        )
        return context
