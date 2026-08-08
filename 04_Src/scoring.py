"""
Módulo de scoring — Prueba Técnica CREAN

Aplica los modelos entrenados a nuevos clientes sin re-ejecutar el pipeline.

Uso:
    from scoring import scorear_clientes, dimensionar
    resultado = scorear_clientes(df_clientes)
    print(dimensionar(resultado, cobertura_pct=20, factor_captura=0.25))
"""
from pathlib import Path
import numpy as np
import pandas as pd
import joblib

RAIZ = Path(__file__).parent.parent
MODELOS = RAIZ / "05_Resultados" / "modelos"

# Calibración: la suma de probabilidades debe igualar la tasa base observada.
# El entrenamiento con sample_weight infla las probabilidades predichas.
FACTOR_CALIBRACION = 0.03675
TASA_BASE = 5214 / 860223


def cargar_modelos():
    """Carga los modelos de adopción y monto desde disco."""
    adopcion = joblib.load(MODELOS / "modelo_adopcion.pkl")
    monto = joblib.load(MODELOS / "modelo_monto.pkl")
    return adopcion, monto


def _preparar(df: pd.DataFrame, predictores: list) -> np.ndarray:
    """Alinea las columnas del DataFrame con las que espera el modelo."""
    faltantes = [c for c in predictores if c not in df.columns]
    if faltantes:
        raise ValueError(
            f"Faltan {len(faltantes)} variables requeridas. "
            f"Primeras: {faltantes[:5]}"
        )
    return np.ascontiguousarray(
        df[predictores].to_numpy(dtype=np.float32, na_value=np.nan)
    )


def scorear_clientes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica ambos modelos y devuelve el valor esperado por cliente.

    Parámetros
    ----------
    df : DataFrame con las variables de la ABT y la columna 'numero_id'.

    Retorna
    -------
    DataFrame con numero_id, probabilidad calibrada, monto estimado,
    valor esperado y nivel de prioridad (P1-P4).
    """
    m_ado, m_mon = cargar_modelos()

    X_ado = _preparar(df, m_ado["predictores"])
    score = m_ado["modelo"].predict_proba(X_ado)[:, 1]
    prob = np.clip(score * FACTOR_CALIBRACION, 0, 1)

    X_mon = _preparar(df, m_mon["predictores"])
    monto = np.expm1(m_mon["modelo"].predict(X_mon)).clip(0, m_mon["techo"])

    out = pd.DataFrame({
        "numero_id": df["numero_id"].values,
        "prob_adopcion": prob,
        "monto_estimado": monto,
        "valor_esperado": prob * monto,
    })
    out["prioridad"] = pd.qcut(
        out["valor_esperado"].rank(method="first", ascending=False),
        [0, .05, .20, .50, 1.0], labels=["P1", "P2", "P3", "P4"]
    )
    return out


def dimensionar(scores: pd.DataFrame,
                cobertura_pct: int = 20,
                factor_captura: float = 0.25) -> dict:
    """
    Calcula el dimensionamiento para un escenario dado.

    cobertura_pct : % de la base a contactar, priorizada por propensión.
    factor_captura : proporción de propensos que efectivamente adoptan.
    """
    n = int(len(scores) * cobertura_pct / 100)
    sel = scores.nlargest(n, "prob_adopcion")
    adoptantes = sel["prob_adopcion"].sum() * factor_captura
    volumen = sel["valor_esperado"].sum() * factor_captura

    return {
        "clientes_contactados": n,
        "adoptantes_esperados": round(adoptantes),
        "tasa_conversion_pct": round(adoptantes / n * 100, 2),
        "volumen_MM": round(volumen / 1e6),
        "ticket_medio_MM": round(volumen / adoptantes / 1e6, 1) if adoptantes else 0,
    }