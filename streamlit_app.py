# streamlit_app.py
import math
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cotización Courier", page_icon="📦", layout="wide")

# ---------- ENCABEZADO ----------
st.markdown(
    """
    <div style="background:#00b0d7;height:44px;border-radius:8px;
                display:flex;align-items:center;justify-content:center;
                color:white;font-weight:700;">COTIZACIÓN COURIER</div>
    """,
    unsafe_allow_html=True,
)
st.caption("Cargá los bultos. Dimensiones en cm y peso en kg.")

# ---------- SIDEBAR (parámetros visuales) ----------
with st.sidebar:
    st.header("⚙️ Parámetros")
    factor_vol = st.number_input("Factor volumétrico (cm³/kg)", min_value=1000, value=5000, step=100)
    tarifa_flete = st.number_input("Tarifa flete (USD/kg)", min_value=0.0, value=23.00, step=0.10)
    handling = st.number_input("Handling (USD)", min_value=0.0, value=60.0, step=1.0)
    almac_rate = st.number_input("Almacenaje (USD por kg/día)", min_value=0.0, value=0.80, step=0.10)
    almac_dias = st.number_input("Días de almacenaje", min_value=0, value=4, step=1)

# ---------- TABLA EDITABLE DE BULTOS ----------
DEFAULT = pd.DataFrame([
    {"Cantidad": 1, "Ancho_cm": 56.0, "Alto_cm": 29.0, "Largo_cm": 31.0, "Peso_real_kg": 10.0},
    {"Cantidad": 1, "Ancho_cm": 55.0, "Alto_cm": 42.0, "Largo_cm": 40.0, "Peso_real_kg": 15.0},
])

df = st.data_editor(
    DEFAULT,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "Cantidad": st.column_config.NumberColumn("Cantidad", min_value=1, step=1),
        "Ancho_cm": st.column_config.NumberColumn("Ancho (cm)", min_value=0.0, step=0.1),
        "Alto_cm":  st.column_config.NumberColumn("Alto (cm)",  min_value=0.0, step=0.1),
        "Largo_cm": st.column_config.NumberColumn("Largo (cm)", min_value=0.0, step=0.1),
        "Peso_real_kg": st.column_config.NumberColumn("Peso real (kg)", min_value=0.0, step=0.1),
    },
    key="bultos",
)

# ---------- CÁLCULOS BÁSICOS SOLO PARA MOSTRAR ----------
def f(x):  # safe float
    try:
        return float(x)
    except Exception:
        return 0.0

if df is not None and len(df):
    qty = df["Cantidad"].map(f)
    A = df["Ancho_cm"].map(f)
    B = df["Alto_cm"].map(f)
    C = df["Largo_cm"].map(f)
    W = df["Peso_real_kg"].map(f)

    vol_unit = (A * B * C) / max(factor_vol, 1)
    vol_total = (vol_unit * qty).sum()
    bruto_total = (W * qty).sum()
    peso_aplicable = max(vol_total, bruto_total)

    # ---------- MÉTRICAS ----------
    st.subheader("📦 Resumen de pesos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Peso volumétrico (kg)", f"{vol_total:,.2f}")
    c2.metric("Peso bruto (kg)", f"{bruto_total:,.2f}")
    c3.metric("Peso aplicable (kg)", f"{peso_aplicable:,.2f}")
    c4.metric("Factor volumétrico", f"{factor_vol}")

    # tabla de apoyo (visual)
    show = df.copy()
    show["Peso vol. unitario (kg)"] = vol_unit
    show["Peso vol. total (kg)"] = vol_unit * qty
    show["Peso real total (kg)"] = W * qty
    st.dataframe(
        show[
            ["Cantidad","Ancho_cm","Alto_cm","Largo_cm","Peso_real_kg",
             "Peso vol. unitario (kg)","Peso vol. total (kg)","Peso real total (kg)"]
        ].round(2),
        use_container_width=True
    )

    # ---------- DESGLOSE SIMPLE (visual) ----------
    st.subheader("💰 Desglose visual (demo)")
    flete = tarifa_flete * peso_aplicable
    almacenaje = almac_rate * peso_aplicable * almac_dias
    desglose = pd.DataFrame([
        {"Concepto":"Handling", "Valor (USD)": handling, "Cálculo":"monto fijo (+IVA)"},
        {"Concepto":"Almacenaje", "Valor (USD)": almacenaje, "Cálculo":f"{almac_rate:.2f} x kg x día"},
        {"Concepto":"Flete internacional", "Valor (USD)": flete, "Cálculo":f"{tarifa_flete:.2f} x kg/vol"},
    ])
    st.dataframe(desglose.round(2), use_container_width=True)

else:
    st.info("Agregá al menos un bulto para ver los cálculos.")
