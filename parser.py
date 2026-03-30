"""PDF parser for Turbus/Pullman cuponera."""

import io
import re
from dataclasses import dataclass

import fitz  # pymupdf


@dataclass
class Cupon:
    numero: int  # 1-10
    origen: str
    destino: str
    numero_cupon: str
    clave: str


@dataclass
class Cuponera:
    empresa: str
    transaccion: str
    reserva: str
    pasajero: str
    rut: str
    cantidad: int
    precio: int
    cupones: list[Cupon]


def _ocr_text(path: str) -> str:
    """Extract text via OCR for image-based PDFs."""
    import pytesseract
    from PIL import Image

    doc = fitz.open(path)
    parts = []
    for page in doc:
        for img in page.get_images(full=True):
            xref = img[0]
            base_img = doc.extract_image(xref)
            image = Image.open(io.BytesIO(base_img["image"]))
            parts.append(pytesseract.image_to_string(image))
    doc.close()
    return "\n".join(parts)


def parse_pdf(path: str) -> Cuponera:
    """Extract all coupons from a Turbus or Pullman cuponera PDF."""
    doc = fitz.open(path)
    text = "\n".join(page.get_text() for page in doc)
    doc.close()

    # Image-only PDF → OCR fallback
    if len(text.strip()) < 30:
        text = _ocr_text(path)
        return _parse_pullman(text)

    transaccion = _extract(r"N°\s*TRANSACCI[OÓ]N:\s*(\d+)", text)
    reserva = _extract(r"N°\s*DE\s*RESERVA:\s*(\S+)", text)
    pasajero = _extract(r"PASAJERO:\s*(.+)", text)
    rut = _extract(r"RUT\s*/\s*Pasaporte\s*/\s*DNI:\s*(\S+)", text)
    precio_str = _extract(r"MONTO\s*TOTAL:\s*CLP\$\s*([\d.]+)", text)
    precio = int(precio_str.replace(".", "")) if precio_str else 0

    cupones = _parse_cupones(text)
    return Cuponera(
        empresa="Turbus",
        transaccion=transaccion,
        reserva=reserva,
        pasajero=pasajero,
        rut=rut,
        cantidad=len(cupones),
        precio=precio,
        cupones=cupones,
    )


def _extract(pattern: str, text: str) -> str:
    m = re.search(pattern, text)
    return m.group(1).strip() if m else ""


def _parse_pullman(text: str) -> Cuponera:
    """Parse image-OCR output from a Pullman Costa cuponera."""
    # Extract coupon codes: MOT + up to 12 alphanumeric/space chars, then strip spaces
    raw_codes = re.findall(r"MOT[A-Z0-9 ]{7,12}", text, re.IGNORECASE)
    coupon_codes = [re.sub(r"[\s,]+", "", c).upper() for c in raw_codes]
    # Reservation: MC followed by digits
    reserva_m = re.search(r"MC\d{10,}", text, re.IGNORECASE)
    reserva = reserva_m.group(0).upper() if reserva_m else "PULLMAN"
    # RUT: first occurrence of XX.XXX.XXX-X pattern
    rut_m = re.search(r"\d{1,2}\.\d{3}\.\d{3}[-.]\d", text)
    rut = rut_m.group(0) if rut_m else ""
    # Passenger: first GERMAN ... line
    name_m = re.search(r"(GERMAN\s+\S+)", text, re.IGNORECASE)
    pasajero = name_m.group(1).strip() if name_m else ""
    # Date of issue
    date_m = re.search(r"(\d{2}/\d{2}/\d{4})", text)
    fecha_emision = date_m.group(1) if date_m else ""

    cupones = [
        Cupon(
            numero=i + 1,
            origen="Santiago",
            destino="Quilpué",
            numero_cupon=code.upper(),
            clave=code.upper(),
        )
        for i, code in enumerate(coupon_codes)
    ]
    return Cuponera(
        empresa="Pullman Costa",
        transaccion=fecha_emision,
        reserva=reserva,
        pasajero=pasajero,
        rut=rut,
        cantidad=len(cupones),
        precio=0,
        cupones=cupones,
    )


def _parse_cupones(text: str) -> list[Cupon]:
    pattern = re.compile(
        r"CUP[OÓ]N\s+(\d+):\s*\n\s*(.+?)\s*-\s*(.+?)\s*\n"
        r"\s*N[°º]\s*de\s*cup[oó]n:\s*(\d+)\s*\n"
        r"\s*Clave:\s*(\d+)",
        re.IGNORECASE,
    )
    cupones = []
    for m in pattern.finditer(text):
        cupones.append(
            Cupon(
                numero=int(m.group(1)),
                origen=m.group(2).strip(),
                destino=m.group(3).strip(),
                numero_cupon=m.group(4).strip(),
                clave=m.group(5).strip(),
            )
        )
    cupones.sort(key=lambda c: c.numero)
    return cupones
