import io
from openpyxl.workbook import Workbook
from django.utils.translation import gettext as _
from openpyxl.worksheet.worksheet import Worksheet
from xtra.base_exporter import BaseExcelExporter


class PortfolioFullExcelExporter:
    def __init__(
        self,
        statistics_exporter: BaseExcelExporter,
        option_exporter: BaseExcelExporter,
        performance_exporter: BaseExcelExporter,
        action_exporter: BaseExcelExporter,
        receivable_exporter: BaseExcelExporter,
    ):
        self.sheet_name_map = {
            _('Statistics'): statistics_exporter,
            _('Options'): option_exporter,
            _('Performances'): performance_exporter,
            _('Actions'): action_exporter,
            _('Receivables'): receivable_exporter,
        }

    def generate_excel(self):
        output = io.BytesIO()
        workbook = Workbook()

        for sheet_name, exporter in self.sheet_name_map.items():
            new_worksheet = workbook.create_sheet(title=sheet_name)
            self._populate_sheet(new_worksheet, exporter)

        if 'Sheet' in workbook.sheetnames:
            del workbook['Sheet']

        workbook.save(output)
        output.seek(0)
        return output

    def _populate_sheet(self, worksheet: Worksheet, exporter: BaseExcelExporter):
        offset = 2
        data = exporter.get_data()

        worksheet.sheet_view.rightToLeft = True

        for offset_index in range(offset):
            worksheet.append([])

        for row in data:
            worksheet.append(exporter._get_row_data_for_worksheet(row))

        exporter._setup_template(worksheet)
