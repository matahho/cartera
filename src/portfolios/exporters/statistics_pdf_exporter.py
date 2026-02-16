from django.utils.translation import gettext_lazy as _
from portfolios.exporters.statistics_data_export_mixin import StatisticsDataExportMixin
from securities.models.security import SecurityTypeChoices
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin


class StatisticsPDFExporter(
    StatisticsDataExportMixin, PDFTableExportMixin, BasePDFExporter
):
    template_name = 'pdf_exports/statistics_portfolio_report.html'
    js_delay_ms = 2000
    table_title = _('Portfolio Statistics')

    def get_formatted_data(self):
        formatted_data = {
            col.name: self._get_formatted_cell(self.serialized_data, col)
            for col in self.get_columns()
        }
        formatted_data.update(self._format_pie_chart_data())

        return formatted_data

    def _format_pie_chart(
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

    def _format_pie_chart_data(self):
        pie_chart_data = (
            ('industry_distribution', 'value', 'industry_name', _('industry')),
            ('security_distribution', 'total_value', 'name', _('stock')),
            ('security_type_distribution', 'total_value', 'security_type', _('asset')),
        )
        formatted_pie_chart_data = {}

        for key, value_name, item_name, other_items_keyword in pie_chart_data:
            dict_value = self.serialized_data.get(key)
            if dict_value:
                formatted_pie_chart_data[key] = self._format_pie_chart(
                    dict_value,
                    value_name=value_name,
                    item_name=item_name,
                    other_items_keyword=other_items_keyword,
                )

        if len(formatted_pie_chart_data.get('security_type_distribution', {})) > 0:
            for item in formatted_pie_chart_data['security_type_distribution']:
                item['security_type'] = SecurityTypeChoices(item['security_type']).label

        return formatted_pie_chart_data
