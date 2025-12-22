from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from securities.models.security import SecurityTypeChoices


class StatisticsPDFExporter(BasePDFExporter):
    template_name = 'pdf_exports/statistics_portfolio_report.html'
    js_delay_ms = 2000

    def get_title(self):
        return _('Portfolio-PDF-Report')

    def get_formatted_data_for_report(self):
        formatter = StatisticsPDFDataFormatter(self._data)
        return formatter.get_formatted_data()

    def get_context(self) -> dict:
        context = {
            'title': self.get_title(),
            'data': self.get_formatted_data_for_report(),
        }
        return context


class StatisticsPDFDataFormatter:
    def __init__(self, data):
        self._formatted_data = data

    def _format_for_pie_chart(
        self,
        items,
        value_name,
        item_name,
        other_items_keyword,
        percent_threshold=10,
        percent_round=2,
    ):
        total_value = sum(item[value_name] for item in items)
        sorted_items = sorted(items, key=lambda x: x[value_name], reverse=True)

        formatted_items = []

        for item in sorted_items:
            item['percent'] = round(
                (item[value_name] / total_value) * 100, percent_round
            )

        above_threshold_items = [
            item for item in sorted_items if item['percent'] >= percent_threshold
        ]
        below_threshold_items = [
            item for item in sorted_items if item['percent'] < percent_threshold
        ]

        if below_threshold_items:
            others_item = {
                item_name: f'{len(below_threshold_items)} {other_items_keyword} زیر {percent_threshold}٪',
                value_name: sum(item[value_name] for item in below_threshold_items),
                'percent': sum(item['percent'] for item in below_threshold_items),
            }
            formatted_items = above_threshold_items + [others_item]

        formatted_items = above_threshold_items

        return formatted_items

    def _prepare_pie_chart_data(self):
        pie_chart_data = (
            ('industry_distribution', 'value', 'industry_name', _('industry')),
            ('security_distribution', 'total_value', 'name', _('stock')),
            ('security_type_distribution', 'total_value', 'security_type', _('asset')),
        )

        for key_in_data, value_name, item_name, other_items_keyword in pie_chart_data:
            items = self._formatted_data.get(key_in_data)
            if items:
                self._formatted_data[key_in_data] = self._format_for_pie_chart(
                    items,
                    value_name=value_name,
                    item_name=item_name,
                    other_items_keyword=other_items_keyword,
                )

        for item in self._formatted_data.get('security_type_distribution'):
            item['security_type'] = SecurityTypeChoices(item['security_type']).label

    def _format_gain_values(self):
        for key in ('gain', 'annual_gain', 'monthly_gain', 'daily_gain'):
            self._formatted_data[f'formatted_{key}'] = self._round_number(
                self._formatted_data.get(key)
            )

    def _round_number(self, value):
        if value is None:
            return '-'
        else:
            return '{:,.0f}'.format(abs(round(value, 0)))

    def _format_mwrr_values(self):
        for key in ('mwrr', 'annual_mwrr', 'monthly_mwrr', 'daily_mwrr'):
            self._formatted_data[f'formatted_{key}'] = self._format_percentage(
                self._formatted_data.get(key)
            )

    def _format_percentage(self, value):
        if value is None:
            return '-'
        else:
            return '{:,.2f}'.format(round(abs(value) * 100, 2))

    def _format_summary_numbers(self):
        self._formatted_data['value_of_securities_minus_commission'] = '{:,}'.format(
            self._formatted_data['value_of_securities_minus_commission']
        )
        self._formatted_data['value_of_receivables'] = '{:,}'.format(
            int(self._formatted_data['value_of_receivables'])
        )
        self._formatted_data['total_nav_minus_commission'] = '{:,}'.format(
            int(self._formatted_data['total_nav_minus_commission'])
        )

        balance = self._formatted_data['balance']

        self._formatted_data['broker_current_balance'] = '{:,.0f}'.format(
            round(abs(balance), 0)
        )
        self._formatted_data['brokerage_cash'] = '{:,.0f}'.format(
            round(abs(balance) if balance > 0 else 0, 0)
        )
        self._formatted_data['total_debt'] = '{:,.0f}'.format(round(abs(balance), 0))

    def get_formatted_data(self):
        self._prepare_pie_chart_data()
        self._format_gain_values()
        self._format_mwrr_values()
        self._format_summary_numbers()

        return self._formatted_data
