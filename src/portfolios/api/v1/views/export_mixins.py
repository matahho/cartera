from django.http import HttpResponse
from django.utils.translation import gettext
from rest_framework.decorators import action
from rest_framework.exceptions import APIException

from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import HasPortfolioViewAccess
from xtra.exporters.base_excel_exporter import BaseExcelExporter
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from core.utils.jalali import jalali_date
from xtra.exporters.utils.persian import to_persian_digits
from django.conf import settings
from rest_framework import status


class PortfolioExporterViewMixin:
    pdf_exporter = None
    excel_exporter = None
    report_base_name = None
    data_fetch_method = 'list'

    def get_exporter_extra_kwargs(self) -> dict:
        """
        Override this in viewsets to pass extra arguments to exporters.
        Called by get_excel_exporter() and get_pdf_exporter().
        """
        return {}

    def get_excel_exporter(self, serialized_data) -> BaseExcelExporter | None:
        if not self.excel_exporter:
            raise NotImplementedError

        return self.excel_exporter(
            serialized_data=serialized_data,
            title=self.get_report_title(),
            **self.get_exporter_extra_kwargs(),
        )

    def get_pdf_exporter(self, serialized_data) -> BasePDFExporter | None:
        if not self.pdf_exporter:
            raise NotImplementedError

        return self.pdf_exporter(
            serialized_data=serialized_data,
            title=self.get_report_title(),
            **self.get_exporter_extra_kwargs(),
        )

    def get_report_metadata(self) -> dict:
        return {
            'portfolio_name': self.request.portfolio.name,
            'from_date': None,
            'to_date': None,
            'at_date': None,
        }

    def get_file_name(self) -> str:
        metadata = self.get_report_metadata()
        parts = [self.report_base_name.replace(' ', '-')]

        if from_date := metadata.get('from_date'):
            parts.append(f'from-{jalali_date(from_date)}')

        if to_date := metadata.get('to_date'):
            parts.append(f'to-{jalali_date(to_date)}')

        if at_date := metadata.get('at_date'):
            parts.append(f'at-{jalali_date(at_date)}')

        return '-'.join(parts)

    def get_report_title(self) -> str:
        metadata = self.get_report_metadata()
        title = gettext(self.report_base_name)

        if portfolio_name := metadata.get('portfolio_name'):
            title += gettext(' portfolio {portfolio_name}').format(
                portfolio_name=portfolio_name
            )
        if from_date := metadata.get('from_date'):
            title += gettext(' from date {date}').format(
                date=jalali_date(from_date, delimiter='/')
            )
        if to_date := metadata.get('to_date'):
            title += gettext(' to date {date}').format(
                date=jalali_date(to_date, delimiter='/')
            )
        if at_date := metadata.get('at_date'):
            title += gettext(' at date {date}').format(
                date=jalali_date(at_date, delimiter='/')
            )
        if settings.LANGUAGE_CODE == 'fa':
            title = to_persian_digits(title)

        return title

    def _get_data_for_exporters(self, request, *args, **kwargs):
        response = getattr(self, self.data_fetch_method)(request, *args, **kwargs)
        if not status.is_success(response.status_code):
            exc = APIException(detail=response.data)
            exc.status_code = response.status_code
            raise exc
        return response.data

    @action(
        detail=False,
        url_path='excel-export',
        url_name='excel-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def excel_export(self, request, *args, **kwargs):
        exporter = self.get_excel_exporter(
            serialized_data=self._get_data_for_exporters(request, *args, **kwargs)
        )
        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{self.get_file_name()}.xlsx"'
        )
        return response

    @action(
        detail=False,
        url_path='pdf-export',
        url_name='pdf-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
        pagination_class=None,
    )
    def pdf_export(self, request, *args, **kwargs):
        exporter = self.get_pdf_exporter(
            self._get_data_for_exporters(request, *args, **kwargs)
        )
        output = exporter.generate_pdf()
        response = HttpResponse(
            output.read(),
            content_type='application/pdf',
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{self.get_file_name()}.pdf"'
        )
        return response
