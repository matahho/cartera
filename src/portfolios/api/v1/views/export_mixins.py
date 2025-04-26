from django.http import HttpResponse
from rest_framework.decorators import action
from portfolios.api.permissions import IsManagerOfThePortfolio
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter


class PortfolioExcelExporterViewMixin:
    exporter = None
    exported_file_name_prefix = None

    def get_exporter(self, request) -> BasePortfolioExcelExporter:
        assert self.exporter is not None, 'You must provide a exporter class to be used'

        filtered_qs = self.filter_queryset(self.get_queryset())
        return self.exporter(queryset=filtered_qs)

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

        filename = f'{exporter.get_title().replace(" ", "-")}.xlsx'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
