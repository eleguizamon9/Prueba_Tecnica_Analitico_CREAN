import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="CREAN — App de Inversiones", layout="wide")

@st.cache_data
def cargar():
    return pd.read_parquet(Path(__file__).parent / "datos_tablero.parquet")

df = cargar()

st.title("App de Inversiones CREAN — Tablero de oportunidad")
st.caption("Priorización de clientes y dimensionamiento de la oportunidad de negocio")

# ── Filtros ──
with st.sidebar:
    st.header("Parámetros")
    escenario = st.select_slider("Factor de captura",
                                 options=[0.10, 0.25, 0.40],
                                 value=0.25,
                                 format_func=lambda x: f"{int(x*100)}%")
    cobertura = st.slider("Cobertura comercial (% base)", 5, 100, 20, 5)
    segs = st.multiselect("Segmento", sorted(df["segmento"].dropna().unique()))
    tipos = st.multiselect("Tipo de oportunidad", sorted(df["tipo_oportunidad"].unique()))

d = df.copy()
if segs:  d = d[d["segmento"].isin(segs)]
if tipos: d = d[d["tipo_oportunidad"].isin(tipos)]

n_contacto = int(len(d) * cobertura / 100)
sel = d.nlargest(n_contacto, "prob_calibrada")

vol = sel["valor_esperado"].sum() * escenario
ado = sel["prob_calibrada"].sum() * escenario

# ── KPIs ──
c1, c2, c3, c4 = st.columns(4)
c1.metric("Clientes a contactar", f"{n_contacto:,}")
c2.metric("Adoptantes esperados", f"{ado:,.0f}")
c3.metric("Volumen esperado", f"${vol/1e6:,.0f} MM")
c4.metric("Ticket medio", f"${vol/ado/1e6:,.1f} MM" if ado else "—")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Oportunidad", "🎯 Segmentos", "📈 Eficiencia", "📋 Lista priorizada"])

with tab1:
    a, b = st.columns(2)
    with a:
        p = d.groupby("prioridad", observed=True)["valor_esperado"].sum()/1e6*escenario
        st.plotly_chart(px.bar(x=p.index.astype(str), y=p.values,
                               labels={"x":"Prioridad","y":"Volumen (MM COP)"},
                               title="Volumen por prioridad"), use_container_width=True)
    with b:
        t = d.groupby("tipo_oportunidad")["valor_esperado"].sum()/1e6*escenario
        st.plotly_chart(px.pie(values=t.values, names=t.index,
                               title="Migración vs conversión"), use_container_width=True)

    st.subheader("Oportunidad de conversión (saldo ocioso)")
    oc = d[(d["tiene_inversion"]==0) & (d["saldo_transaccional"]>0)]
    x, y, z = st.columns(3)
    x.metric("Clientes sin invertir", f"{len(oc):,}")
    y.metric("Saldo agregado", f"${oc['saldo_transaccional'].sum()/1e9:,.1f} mil MM")
    z.metric("Al capturar 1%", f"${oc['saldo_transaccional'].sum()*0.01/1e6:,.0f} MM")

with tab2:
    r = d.groupby("segmento").agg(
        clientes=("numero_id","size"),
        prob_media=("prob_calibrada","mean"),
        monto_mediano=("monto_estimado","median"),
        volumen_MM=("valor_esperado", lambda s: s.sum()*escenario/1e6),
    ).round(2).sort_values("volumen_MM", ascending=False)
    st.dataframe(r, use_container_width=True)
    st.plotly_chart(px.bar(r.reset_index(), x="segmento", y="volumen_MM",
                           title="Volumen por segmento"), use_container_width=True)

with tab3:
    lift = d.groupby("decil_propension").agg(
        clientes=("numero_id","size"),
        adoptantes=("objetivo_adopcion","sum")).reset_index()
    lift["captura_acum"] = lift["adoptantes"].cumsum()/lift["adoptantes"].sum()*100
    fig = px.line(lift, x=lift["decil_propension"]*10, y="captura_acum", markers=True,
                  labels={"x":"% base contactada","captura_acum":"% adoptantes capturados"},
                  title="Curva de captura acumulada")
    fig.add_shape(type="line", x0=0, y0=0, x1=100, y1=100, line=dict(dash="dash"))
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(lift, use_container_width=True)

with tab4:
    st.dataframe(
        sel.nlargest(1000, "valor_esperado")[
            ["numero_id","prob_calibrada","monto_estimado","valor_esperado",
             "segmento","prioridad","tipo_oportunidad"]],
        use_container_width=True, height=500)
    st.download_button("⬇️ Descargar lista completa",
                       sel.to_csv(index=False).encode("utf-8"),
                       "clientes_priorizados.csv", "text/csv")