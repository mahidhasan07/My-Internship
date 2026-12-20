"""Safe reading of files a user attaches (PDF, Word .docx, text/CSV, images).

Protection:
- Only the allowed types (config.UPLOAD_TYPES) up to config.UPLOAD_MAX_MB; the file's first bytes must
  match its type (a renamed .exe is rejected).
- Files are kept in the browser session's memory only. Nothing is written to disk or run.
- PDFs: at most 30 pages are read; Word files: the zip is checked against "zip bombs";
  images: re-encoded to a small PNG (removes hidden data and blocks "pixel bombs").
"""
import io
import re
import zipfile

import config

MAGIC = {"pdf": [b"%PDF"], "docx": [b"PK\x03\x04"], "png": [b"\x89PNG\r\n\x1a\n"], "jpg": [b"\xff\xd8\xff"],
         "jpeg": [b"\xff\xd8\xff"], "webp": [b"RIFF"]}
IMAGE_TYPES = {"png", "jpg", "jpeg", "webp"}
MAX_PDF_PAGES = 30
MAX_TEXT_CHARS = 60_000
MAX_DOCX_UNCOMPRESSED = 30 * 1024 * 1024


class UploadRejected(ValueError):
    pass


def read_upload(name: str, data: bytes) -> dict:
    """{"name", "kind": "document"|"image", "text", "thumb" (PNG bytes for images), "pages"} or UploadRejected."""
    clean_name = re.sub(r"[^\w.\- ()]", "_", (name or "file"))[-80:]
    ext = clean_name.rsplit(".", 1)[-1].lower() if "." in clean_name else ""
    if ext not in config.UPLOAD_TYPES:
        raise UploadRejected(f"{clean_name}: this file type is not allowed.")
    if len(data) > config.UPLOAD_MAX_MB * 1024 * 1024:
        raise UploadRejected(f"{clean_name}: the file is larger than {config.UPLOAD_MAX_MB} MB.")
    if not data:
        raise UploadRejected(f"{clean_name}: the file is empty.")
    if ext in MAGIC and not any(data.startswith(m) for m in MAGIC[ext]):
        raise UploadRejected(f"{clean_name}: the file content does not match its type.")
    if ext == "webp" and data[8:12] != b"WEBP":
        raise UploadRejected(f"{clean_name}: the file content does not match its type.")
    if ext in IMAGE_TYPES:
        return {"name": clean_name, "kind": "image", "text": "", "thumb": _thumbnail(clean_name, data), "pages": 0}
    if ext == "pdf":
        text, pages = _pdf_text(clean_name, data)
    elif ext == "docx":
        text, pages = _docx_text(clean_name, data), 0
    else:
        if b"\x00" in data[:4096]:
            raise UploadRejected(f"{clean_name}: this does not look like a text file.")
        text, pages = data.decode("utf-8", errors="replace"), 0
    text = re.sub(r"[ \t]+", " ", text)[:MAX_TEXT_CHARS].strip()
    return {"name": clean_name, "kind": "document", "text": text, "thumb": None, "pages": pages}


def _thumbnail(name, data):
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = 40_000_000
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        with Image.open(io.BytesIO(data)) as image:
            image = image.convert("RGB")
            image.thumbnail((900, 900))
            out = io.BytesIO()
            image.save(out, format="PNG", optimize=True)
            return out.getvalue()
    except Exception as error:  # broken, fake or oversized picture
        raise UploadRejected(f"{name}: the picture could not be opened safely.") from error


def _pdf_text(name, data):
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise UploadRejected(f"{name}: the PDF is password-protected.")
        pages = reader.pages[:MAX_PDF_PAGES]
        text = "\n".join((p.extract_text() or "") for p in pages)
        return text, len(reader.pages)
    except UploadRejected:
        raise
    except Exception as error:
        raise UploadRejected(f"{name}: the PDF could not be read.") from error


def _docx_text(name, data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > MAX_DOCX_UNCOMPRESSED:
                raise UploadRejected(f"{name}: the Word file is too large inside.")
            xml = z.read("word/document.xml").decode("utf-8", errors="replace")
    except UploadRejected:
        raise
    except Exception as error:
        raise UploadRejected(f"{name}: the Word file could not be read.") from error
    xml = re.sub(r"</w:p>", "\n", xml)
    return re.sub(r"<[^>]+>", "", xml)
