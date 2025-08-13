from abc import ABC, abstractmethod
from django.template.loader import render_to_string
from playwright.sync_api import sync_playwright
from django.conf import settings


class BasePDFExporter(ABC):
    template_name: str = ''
    js_delay_ms: int = 0

    def __init__(self, serialized_data: list):
        self._data = serialized_data

    def get_base_url(self):
        return settings.PUBLIC_BASE_URL

    @abstractmethod
    def get_context(self) -> dict:
        raise NotImplementedError

    def get_title(self) -> str:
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
            - displayHeaderFooter (bool): Whether to show headers/footers
        """
        return {
            'format': 'A4',
            'landscape': False,
            'scale': 1,
            'print_background': True,
        }

    def generate_pdf(self) -> bytes:
        html_content = self._render_html_template_as_str()
        with sync_playwright() as sync_playwright_obj:
            browser = sync_playwright_obj.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(html_content, wait_until='networkidle')
            page.wait_for_timeout(self.js_delay_ms)
            pdf_options = self._get_pdf_options()
            pdf_content = page.pdf(**pdf_options)
            browser.close()
        return pdf_content
