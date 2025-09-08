from django.db.models import Prefetch
from django.forms import DateField
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.viewsets import GenericViewSet

from accounts.permissions import HasCarteraAccess
from core.utils.jalali import jalali_date
from portfolios.api.permissions import HasPortfolioViewAccess, HasPortfolioEditAccess
from portfolios.api.v1.filters.portfolio import PortfolioFilter
from portfolios.api.v1.serializers.portfolio import PortfolioWithAccessSerializer
from portfolios.codal_exporter import PortfolioCodalReportGenerator
from portfolios.models import Portfolio
from portfolios.models.portfolio import PortfolioAccess


class PortfolioViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    GenericViewSet,
):
    serializer_class = PortfolioWithAccessSerializer
    lookup_url_kwarg = 'portfolio_uuid'
    lookup_field = 'uuid'
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioFilter

    def get_permissions(self):
        permissions = super().get_permissions()
        if self.request.method in ['PATCH', 'DELETE']:
            perm = HasPortfolioEditAccess()
            permissions.append(perm)
        return permissions

    def get_queryset(self):
        return Portfolio.objects.filter(
            user_accesses__user=self.request.user
        ).prefetch_related(
            Prefetch(
                'user_accesses',
                queryset=PortfolioAccess.objects.filter(user=self.request.user),
                to_attr='current_user_accesses',
            )
        )

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='start_date',
                location=OpenApiParameter.QUERY,
                description='Specify start of target interval',
                required=True,
                type=str,
            ),
            OpenApiParameter(
                name='end_date',
                location=OpenApiParameter.QUERY,
                description='Specify end of target interval',
                required=True,
                type=str,
            ),
        ],
    )
    @action(
        detail=True,
        url_path='codal-export',
        url_name='codal-export',
        permission_classes=[HasCarteraAccess, HasPortfolioViewAccess],
    )
    def codal_export(self, request, *args, **kwargs):
        start_date_str = request.GET.get('start_date', '').strip()
        if start_date_str == '':
            raise ValidationError(_('start_date query param is required'))
        start_date = DateField().to_python(start_date_str)
        end_date_str = request.GET.get('end_date', '').strip()
        if end_date_str == '':
            raise ValidationError(_('end_date query param is required'))
        end_date = DateField().to_python(end_date_str)

        exporter = PortfolioCodalReportGenerator(
            portfolio=self.get_object(), start_date=start_date, end_date=end_date
        )
        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        filename = f'Codal-Export-from({jalali_date(start_date)})-to({jalali_date(end_date)}).xlsx'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
