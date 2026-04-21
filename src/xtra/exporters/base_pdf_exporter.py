import io
from abc import ABC, abstractmethod
from django.template.loader import render_to_string
from playwright.sync_api import sync_playwright

from core.utils.jalali import jalali_datetime
from django.utils import timezone


class BasePDFExporter(ABC):
    template_name: str = ''
    js_delay_ms: int = 0

    def __init__(self, serialized_data: list):
        self._data = serialized_data

    @abstractmethod
    def get_context(self) -> dict:
        raise NotImplementedError

    def _render_html_template_as_str(self):
        context = self.get_context()
        html_string = render_to_string(self.template_name, context=context)
        return html_string

    def _get_pdf_options(self) -> dict:
        """
        Common options include:
            - format (str): Page size, e.g., 'A4', 'A2', 'Letter'
            - landscape (bool): Whether to render in landscape orientation
            - scale (float): Scale factor for the page (default is 1)
            - margin (dict): Custom page margins
            - display_header_footer (bool): Whether to show headers/footers
        """
        footer_html = render_to_string('pdf_exports/footer.html')
        footer_html = footer_html.format(
            jalali_timestamp=jalali_datetime(datetime_obj=timezone.now())
        )
        return {
            'format': 'A4',
            'landscape': False,
            'scale': 1,
            'print_background': True,
            'display_header_footer': True,
            'footer_template': footer_html,
        }

    def generate_pdf(self) -> io.BytesIO:
        output = io.BytesIO()
        html_content = self._render_html_template_as_str()
        with sync_playwright() as sync_playwright_obj:
            browser = sync_playwright_obj.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(html_content, wait_until='networkidle', timeout=50000)
            page.wait_for_timeout(self.js_delay_ms)
            pdf_options = self._get_pdf_options()
            pdf_content = page.pdf(**pdf_options)
            output.write(pdf_content)
            output.seek(0)
            browser.close()

        return output
