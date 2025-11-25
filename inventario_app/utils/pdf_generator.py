from pathlib import Path
from typing import Dict


def create_pdf_comprobante(data: Dict, output_dir: Path) -> Path:
    try:
        from fpdf import FPDF
    except Exception:
        # Si fpdf2 no está instalado aún, retorna ruta prevista sin crear archivo
        return output_dir / "comprobante.pdf"

    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / "comprobante.pdf"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, txt="Comprobante de Movimiento", ln=True)
    for k, v in data.items():
        pdf.cell(0, 8, txt=f"{k}: {v}", ln=True)
    pdf.output(str(pdf_path))
    return pdf_path