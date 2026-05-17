"""
Tool: Word to PDF
Route: POST /api/word-to-pdf
"""
import io
import os
import base64
import tempfile
from pathlib import Path
from flask import Blueprint, request, jsonify

bp = Blueprint("word_to_pdf", __name__)

def _ok(data):  return jsonify({"success": True, **data}), 200
def _err(msg, code=400): return jsonify({"success": False, "error": msg}), code

try:
    from docx2pdf import convert as docx_convert
    HAS_DOCX2PDF = True
except ImportError:
    HAS_DOCX2PDF = False

try:
    import mammoth
    from xhtml2pdf import pisa
    HAS_PURE_FALLBACK = True
except ImportError:
    HAS_PURE_FALLBACK = False


def _word_to_pdf(file_bytes: bytes, filename: str) -> dict:
    # 1. Try Windows/macOS native MS Word conversion first (highest fidelity)
    if HAS_DOCX2PDF:
        try:
            with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tf:
                tf.write(file_bytes)
                docx_path = tf.name

            pdf_path = docx_path.replace(".docx", ".pdf")
            try:
                docx_convert(docx_path, pdf_path)
                with open(pdf_path, "rb") as f:
                    out_bytes = f.read()
                return {
                    "output_b64":      base64.b64encode(out_bytes).decode(),
                    "output_filename": f"{Path(filename).stem}.pdf",
                    "method":          "native_ms_word"
                }
            finally:
                if os.path.exists(docx_path): os.remove(docx_path)
                if os.path.exists(pdf_path):  os.remove(pdf_path)
        except Exception:
            # Native conversion failed or Word not installed, proceed to fallback
            pass

    # 2. Pure Python fallback using mammoth + xhtml2pdf (100% platform-independent)
    if HAS_PURE_FALLBACK:
        try:
            docx_buf = io.BytesIO(file_bytes)
            html_result = mammoth.convert_to_html(docx_buf)
            html_content = f"<html><head><style>body {{ font-family: Helvetica, sans-serif; padding: 20px; }}</style></head><body>{html_result.value}</body></html>"
            
            pdf_buf = io.BytesIO()
            pisa_status = pisa.CreatePDF(io.BytesIO(html_content.encode("utf-8")), dest=pdf_buf)
            if not pisa_status.err:
                out_bytes = pdf_buf.getvalue()
                return {
                    "output_b64":      base64.b64encode(out_bytes).decode(),
                    "output_filename": f"{Path(filename).stem}.pdf",
                    "method":          "pure_python_fallback"
                }
        except Exception as e:
            raise RuntimeError(f"Pure Python conversion failed: {str(e)}")

    raise RuntimeError(
        "No conversion engine found. Install docx2pdf (needs MS Word) or mammoth and xhtml2pdf (pure Python)."
    )


@bp.route("/api/word-to-pdf", methods=["POST"])
def route_word_to_pdf():
    if "file" not in request.files:
        return _err("No file uploaded.")
    f = request.files["file"]
    try:
        return _ok(_word_to_pdf(f.read(), f.filename))
    except Exception as e:
        return _err(str(e))

