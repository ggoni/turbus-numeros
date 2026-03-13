"""PDF parser for Turbus cuponera."""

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


def parse_pdf(path: str) -> Cuponera:
    """Extract all coupons from a Turbus cuponera PDF."""
    doc = fitz.open(path)
    text = "\n".join(page.get_text() for page in doc)
    doc.close()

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
