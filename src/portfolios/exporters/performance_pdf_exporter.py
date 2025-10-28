from core.utils.jalali import jalali_date
from django.utils.translation import gettext_lazy as _
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.market_data import get_sliced_market_index_return_of_a_period
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin
from dateutil import parser


class PerformancePDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/performance_report.html'
    table_title = _('Performances Table')
    title = _('Performance-Export')

    def __init__(self, serialized_data):
        super().__init__(serialized_data)
        self.min_date, self.max_date = self._extract_date_range()

    def _extract_date_range(self):
        if not self._data:
            return None, None

        min_date = parser.isoparse(
            min(self._data, key=lambda x: x['date'])['date']
        ).date()
        max_date = parser.isoparse(
            max(self._data, key=lambda x: x['date'])['date']
        ).date()

        return min_date, max_date

    def _get_headers(self) -> list:
        return [
            _('Date'),
            _('AUM'),
            _('TWRR'),
            _('TWRR Of Period'),
            _('MWRR'),
            _('MWRR Of Period'),
        ]

    def _get_formatted_row(self, data_row):
        def as_percent(value):
            return f'{round(float(value) * 100, 2)}%' if value is not None else '-'

        return [
            jalali_date(parser.isoparse(data_row['date'])).replace('-', '/'),
            '{:,}'.format(data_row['aum']),
            as_percent(data_row['twrr']),
            as_percent(data_row['twrr_of_period']),
            as_percent(data_row['mwrr']),
            as_percent(data_row['mwrr_of_period']),
        ]

    def get_title(self):
        if not self._data:
            return self.title

        min_jalali_date = jalali_date(self.min_date)
        max_jalali_date = jalali_date(self.max_date)

        return _(
            'Performance-Export-from-({min_jalali_date})-to-({max_jalali_date})'
        ).format(
            min_jalali_date=min_jalali_date.replace('-', '/'),
            max_jalali_date=max_jalali_date.replace('-', '/'),
        )

    def get_context(self) -> dict:
        context = super().get_context()
        context['twrr'] = self.get_twrr()
        context['market_index_return'] = self.get_market_index_return()
        return context

    def get_twrr(self):
        if not self._data:
            return None

        twrr = self._data[-1].get('twrr')
        if twrr is None:
            return None

        return round(float(twrr) * 100, 2)

    def get_market_index_return(self):
        if not (self.min_date and self.max_date):
            return None

        market_index_return = get_sliced_market_index_return_of_a_period(
            self.min_date, self.min_date, self.max_date
        )[-1]['return']

        if market_index_return is None:
            return

        return round(float(market_index_return) * 100, 2)
