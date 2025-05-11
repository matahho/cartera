from django.http import HttpResponse
from rest_framework.decorators import action
from portfolios.api.permissions import IsManagerOfThePortfolio
from xtra.base_exporter import BaseExcelExporter


class PortfolioExcelExporterViewMixin:
    exporter = None
    exported_file_name_prefix = None

    def get_exporter(self, filtered_qs) -> BaseExcelExporter:
        if self.exporter:
            return self.exporter(filtered_qs)
        raise NotImplementedError

    def get_file_name(self) -> str:
        raise NotImplementedError

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        permission_classes=[IsManagerOfThePortfolio],
    )
    def excel_export(self, request, *args, **kwargs):
        filtered_qs = self.filter_queryset(self.get_queryset())
        exporter = self.get_exporter(filtered_qs)
        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        filename = self.get_file_name()
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
