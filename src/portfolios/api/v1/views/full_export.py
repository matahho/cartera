import datetime
import pytz
from django.conf import settings
from django.db.models import Q, Sum, Value, FloatField
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.generics import GenericAPIView
from actions.action_exporter import ActionExcelExporter
from actions.models import BaseAction
from portfolios.exporters.performance_exporter import PerformanceExcelExporter
from portfolios.exporters.portfolio_full_exporter import (
    PortfolioFullExcelExporter,
)
from django.utils.translation import gettext_lazy as _
from portfolios.exporters.statistics_exporter import StatisticsExcelExporter
from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.view_mixins import BasePortfolioViewMixin
from receivables.models import Receivable
from receivables.receivable_exporter import ReceivableExcelExporter
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
from securities.option_exporter import OptionExcelExporter


class PortfolioFullExcelExportAPIView(BasePortfolioViewMixin, GenericAPIView):
    target_date_kwarg = 'target_date'

    def _get_portfolio_performance_analyzer(self, portfolio, target_date):
        return PortfolioPerformanceAnalyzer(portfolio, target_date=target_date)

    def _get_option_excel_exporter(
        self, portfolio, target_date, portfolio_performance_analyzer
    ):
        option_filter = Q(
            security__security_type__in=[
                SecurityTypeChoices.OPTION,
                SecurityTypeChoices.INSURER_OPTION,
            ]
        )

        security_changes = (
            SecurityChange.objects.filter(
                option_filter,
                datetime__lte=target_date,
                portfolio=portfolio,
            )
            .distinct('security')
            .select_related('security')
            .prefetch_related('security__option_detail')
        )

        owned_options = [change.security for change in security_changes]

        option_analyzers = [
            PortfolioSecurityAnalyzer(
                target_datetime=datetime.datetime.combine(
                    target_date,
                    datetime.datetime.min.time(),
                    tzinfo=pytz.timezone(settings.TIME_ZONE),
                ),
                security=security,
                portfolio=portfolio,
            )
            for security in owned_options
        ]
        for analyzer in option_analyzers:
            analyzer.calculate_all()

        option_exporter = OptionExcelExporter(
            value_of_stocks_minus_commission=portfolio_performance_analyzer.nav_calculator.value_of_stocks_minus_commission,  # NoQa
            aum_minus_commission=portfolio_performance_analyzer.nav_calculator.aum_minus_commission,
            total_nav_minus_commission=portfolio_performance_analyzer.nav_calculator.total_nav_minus_commission,
            queryset=option_analyzers,
        )

        return option_exporter

    def _get_statistics_exporter(
        self, portfolio, target_date, portfolio_performance_analyzer
    ):
        statistics_obj = PortfolioStatistics(
            portfolio=portfolio_performance_analyzer.portfolio,
            date=target_date,
            units=portfolio_performance_analyzer.nav_calculator.units,
            total_nav=portfolio_performance_analyzer.nav_calculator.total_nav,
            total_nav_minus_commission=portfolio_performance_analyzer.nav_calculator.total_nav_minus_commission,
            aum=portfolio_performance_analyzer.nav_calculator.aum,
            aum_minus_commission=portfolio_performance_analyzer.nav_calculator.aum_minus_commission,
            value_of_stocks=portfolio_performance_analyzer.nav_calculator.value_of_stocks,
            value_of_derivatives=portfolio_performance_analyzer.nav_calculator.value_of_derivatives,
            twrr=portfolio_performance_analyzer.twrr,
            mwrr=portfolio_performance_analyzer.mwrr,
            monthly_mwrr=portfolio_performance_analyzer.monthly_mwrr,
            monthly_twrr=portfolio_performance_analyzer.monthly_twrr,
            annual_mwrr=portfolio_performance_analyzer.annual_mwrr,
            annual_twrr=portfolio_performance_analyzer.annual_twrr,
            daily_twrr=portfolio_performance_analyzer.daily_twrr,
            daily_mwrr=portfolio_performance_analyzer.daily_mwrr,
            gain=portfolio_performance_analyzer.gain,
            daily_gain=portfolio_performance_analyzer.daily_gain,
            monthly_gain=portfolio_performance_analyzer.monthly_gain,
            annual_gain=portfolio_performance_analyzer.annual_gain,
            value_of_receivables=portfolio_performance_analyzer.nav_calculator.value_of_receivables,
            value_of_stocks_minus_commission=portfolio_performance_analyzer.nav_calculator.value_of_stocks_minus_commission,  # NoQa
        )

        return StatisticsExcelExporter([statistics_obj])

    def _get_action_exporter(self, portfolio, target_date):
        return ActionExcelExporter(
            queryset=(
                BaseAction.objects.filter(
                    portfolio=portfolio, datetime__lte=target_date
                )
                .prefetch_related('balance_changes')
                .annotate(
                    balance_change=Coalesce(
                        Sum('balance_changes__change_amount'),
                        Value(0, output_field=FloatField()),
                    )
                )
            ).order_by('-datetime', '-created'),
        )

    def _get_performance_exporter(self, portfolio, target_date):
        return PerformanceExcelExporter(
            queryset=PortfolioStatistics.objects.filter(
                portfolio=portfolio, date__lte=target_date
            )
        )

    def _get_recievables_exporter(self, portfolio, target_date):
        return ReceivableExcelExporter(
            queryset=Receivable.objects.filter(
                portfolio=portfolio, datetime__lte=target_date
            ),
        )

    def _extract_target_date_from_kwargs(self):
        date = self.request.GET.get(self.target_date_kwarg, None)
        if date is None:
            date = timezone.now().date()
        else:
            date = datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        return date

    def get_file_name(self) -> str:
        target_date = self._extract_target_date_from_kwargs()
        file_name = _('portfolio-full-export')
        file_name += _('-at-{target_date}').format(target_date=target_date)
        return f'{file_name}.xlsx'

    def get(self, request, *args, **kwargs):
        self.check_permissions(request)
        target_date = self._extract_target_date_from_kwargs()
        portfolio = request.portfolio

        analyzer = self._get_portfolio_performance_analyzer(portfolio, target_date)

        exporter = PortfolioFullExcelExporter(
            statistics_exporter=self._get_statistics_exporter(
                portfolio, target_date, analyzer
            ),
            option_exporter=self._get_option_excel_exporter(
                portfolio, target_date, analyzer
            ),
            action_exporter=self._get_action_exporter(portfolio, target_date),
            performance_exporter=self._get_performance_exporter(portfolio, target_date),
            receivable_exporter=self._get_recievables_exporter(portfolio, target_date),
        )

        output = exporter.generate_excel()
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        filename = self.get_file_name()
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
