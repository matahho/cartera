from django.http import HttpResponse
from rest_framework.decorators import action

from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import HasPortfolioViewAccess
from xtra.base_exporter import BaseExcelExporter
from xtra.base_pdf_exporter import BasePDFExporter
from urllib.parse import quote


class PortfolioExporterViewMixin:
    pdf_exporter = None
    excel_exporter = None
    exported_file_name_prefix = None

    def get_excel_exporter(self, filtered_qs) -> BaseExcelExporter:
        if self.excel_exporter:
            return self.excel_exporter(filtered_qs)
        raise NotImplementedError

    def get_pdf_exporter(self, serialized_data) -> BasePDFExporter:
        if self.pdf_exporter:
            return self.pdf_exporter(serialized_data)

    def get_file_name(self) -> str:
        raise NotImplementedError

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
    )
    def excel_export(self, request, *args, **kwargs):
        filtered_qs = self.filter_queryset(self.get_queryset())
        exporter = self.get_excel_exporter(filtered_qs)
        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        filename = self.get_file_name()
        encoded_filename = quote(filename.encode('utf-8'))
        response[
            'Content-Disposition'
        ] = f'attachment; filename*=UTF-8\'\'{encoded_filename}.xlsx'
        return response

    @action(
        detail=False,
        url_path='pdf-export',
        url_name='pdf-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
    )
    def pdf_export(self, request, *args, **kwargs):
        filtered_qs = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(filtered_qs, many=True)
        exporter = self.get_pdf_exporter(serializer.data)
        pdf_content = exporter.generate_pdf()
        response = HttpResponse(
            pdf_content,
            content_type='application/pdf',
        )
        filename = self.get_file_name()
        encoded_filename = quote(filename.encode('utf-8'))
        response[
            'Content-Disposition'
        ] = f'attachment; filename*=UTF-8\'\'{encoded_filename}.pdf'
        return response
