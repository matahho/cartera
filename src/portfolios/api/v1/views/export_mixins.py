import datetime
from django.forms import DateField
from django.http import HttpResponse
from rest_framework.decorators import action
from core.utils.jalali import jalali_date
from portfolios.api.permissions import IsManagerOfThePortfolio
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter


class PortfolioExcelExporterViewMixin:
    exporter = None
    exported_file_name_prefix = None
    start_date_kwarg = 'start_date'
    end_date_kwarg = 'end_date'

    def get_exported_start_date(self, request) -> datetime.date | None:
        start_date_str = request.GET.get(self.start_date_kwarg, '').strip()
        if start_date_str == '':
            return None
        return DateField().to_python(start_date_str)

    def get_exported_end_date(self, request) -> datetime.date | None:
        end_date_str = request.GET.get(self.end_date_kwarg, '').strip()
        if end_date_str == '':
            return None
        return DateField().to_python(end_date_str)

    def get_exporter(self, request) -> BasePortfolioExcelExporter:
        assert self.exporter is not None, 'You must provide a exporter class to be used'
        start_date = self.get_exported_start_date(request)
        end_date = self.get_exported_end_date(request)

        filtered_qs = self.filter_queryset(self.get_queryset())
        return self.exporter(
            queryset=filtered_qs, start_date=start_date, end_date=end_date
        )

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        permission_classes=[IsManagerOfThePortfolio],
    )
    def excel_export(self, request, *args, **kwargs):
        exporter = self.get_exporter(request)
        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        filename = (
            f'{self.exported_file_name_prefix}-'
            f'from({jalali_date(exporter.start_date)})-to({jalali_date(exporter.end_date)}).xlsx'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
