from xtra.exporters.base_excel_exporter import BaseExcelExporter
from actions.exporters.action_data_export_mixin import ActionDataExportMixin


class ActionExcelExporter(ActionDataExportMixin, BaseExcelExporter):
    pass
