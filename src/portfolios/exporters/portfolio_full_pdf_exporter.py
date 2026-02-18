from PyPDF2 import PdfMerger
from io import BytesIO


class PortfolioFullPDFExporter:
    def __init__(self, pdf_exporters):
        self.pdf_exporters = pdf_exporters

    def generate_pdf(self) -> BytesIO:
        merger = PdfMerger()

        for pdf_exporter in self.pdf_exporters:
            pdf_output = pdf_exporter.generate_pdf()
            merger.append(pdf_output)

        output = BytesIO()
        merger.write(output)
        merger.close()
        output.seek(0)
        return output
