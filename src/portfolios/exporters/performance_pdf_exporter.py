from datetime import datetime
from django.conf import settings
from core.utils.jalali import jalali_date
from django.utils.translation import gettext_lazy as _
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin


class PerformancePDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_portrait.html'
    table_title = _('Performances')
    title = _('Performance-Export')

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
            jalali_date(datetime.strptime(data_row['date'], settings.DATE_STR_FORMAT)),
            data_row['aum'],
            as_percent(data_row['twrr']),
            as_percent(data_row['twrr_of_period']),
            as_percent(data_row['mwrr']),
            as_percent(data_row['mwrr_of_period']),
        ]

    def get_title(self):
        if not self._data:
            return self.title

        min_date = min(self._data, key=lambda x: x['date'])['date']
        max_date = max(self._data, key=lambda x: x['date'])['date']

        min_jalali_date = jalali_date(datetime.strptime(min_date, '%Y-%m-%d'))
        max_jalali_date = jalali_date(datetime.strptime(max_date, '%Y-%m-%d'))

        return _(
            'Performance-Export-from-({min_jalali_date})-to-({max_jalali_date})'
        ).format(
            min_jalali_date=min_jalali_date,
            max_jalali_date=max_jalali_date,
        )
