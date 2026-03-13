"""Turbus Cuponera Manager — Streamlit UI."""

import tempfile
from pathlib import Path

import streamlit as st

from db import get_all_cupones, get_stats, toggle_usado, upsert_cuponera
from parser import parse_pdf

st.set_page_config(page_title="Cuponera Turbus", page_icon="🚌", layout="wide")
st.title("🚌 Cuponera Turbus")

# --- Upload PDF ---
uploaded = st.file_uploader("Sube una cuponera PDF", type=["pdf"])

if uploaded:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(uploaded.read())
        tmp_path = tmp.name

    cuponera = parse_pdf(tmp_path)
    Path(tmp_path).unlink()

    new = upsert_cuponera(cuponera)
    if new > 0:
        st.success(f"Cuponera **{cuponera.reserva}** cargada: {new} cupones nuevos.")
    else:
        st.info(f"Cuponera **{cuponera.reserva}** ya estaba registrada.")

# --- Stats ---
stats = get_stats()
if stats["total"] > 0:
    cols = st.columns(4)
    cols[0].metric("Cuponeras", stats["cuponeras"])
    cols[1].metric("Total cupones", stats["total"])
    cols[2].metric("Usados", stats["usados"])
    cols[3].metric("Pendientes", stats["pendientes"])

    st.divider()

    # --- Filters ---
    cupones = get_all_cupones()
    reservas = sorted({c["cuponera_reserva"] for c in cupones})

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        filtro_reserva = st.selectbox("Cuponera", ["Todas"] + reservas)
    with col_f2:
        filtro_sentido = st.selectbox("Sentido", ["Todos", "Quilpue → Santiago", "Santiago → Quilpue"])
    with col_f3:
        filtro_estado = st.selectbox("Estado", ["Todos", "Pendiente", "Usado"])

    filtered = cupones
    if filtro_reserva != "Todas":
        filtered = [c for c in filtered if c["cuponera_reserva"] == filtro_reserva]
    if filtro_sentido == "Quilpue → Santiago":
        filtered = [c for c in filtered if c["origen"].lower().startswith("quilp")]
    elif filtro_sentido == "Santiago → Quilpue":
        filtered = [c for c in filtered if c["origen"].lower().startswith("sant")]
    if filtro_estado == "Pendiente":
        filtered = [c for c in filtered if not c["usado"]]
    elif filtro_estado == "Usado":
        filtered = [c for c in filtered if c["usado"]]

    # Pendientes primero, ordenados por nº cupón ascendente
    filtered.sort(key=lambda c: (c["usado"], int(c["numero_cupon"])))

    # --- Ticket cards ---
    for c in filtered:
        usado = bool(c["usado"])
        icon = "✅" if usado else "🎫"
        sentido = f"{c['origen']} → {c['destino']}"
        label = f"{icon} Cupón {c['numero']} — {sentido}"

        with st.expander(label, expanded=not usado):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.text(f"Nº cupón: {c['numero_cupon']}")
                st.text(f"Clave:    {c['clave']}")
            with col2:
                st.text(f"Reserva:  {c['cuponera_reserva']}")
                if c["fecha_uso"]:
                    st.text(f"Usado:    {c['fecha_uso'][:10]}")
            with col3:
                btn_label = "Marcar pendiente" if usado else "Marcar usado"
                if st.button(btn_label, key=c["numero_cupon"]):
                    toggle_usado(c["numero_cupon"], not usado)
                    st.rerun()
else:
    st.info("Sube una cuponera PDF para comenzar.")
