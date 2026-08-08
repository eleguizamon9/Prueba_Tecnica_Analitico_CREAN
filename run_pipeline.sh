#!/usr/bin/env bash
# Pipeline completo — Prueba Técnica CREAN
# Ejecuta todos los notebooks en orden y guarda las versiones con salidas.

set -e   # aborta al primer error

cd "$(dirname "$0")/03_Notebooks"
mkdir -p ../05_Resultados/notebooks_ejecutados

NOTEBOOKS=(
    "00_prueba_conexion.ipynb"
    "01_perfilamiento.ipynb"
    "02_modelo_datos.ipynb"
    "03_features.ipynb"
    "04_segmentacion.ipynb"
    "05_modelo_adopcion.ipynb"
    "06_potencial_inversion.ipynb"
    "07_dimensionamiento.ipynb"
)

echo ""
echo "######################################################"
echo "#  PIPELINE — Prueba Técnica CREAN"
echo "######################################################"

total_inicio=$(date +%s)

for nb in "${NOTEBOOKS[@]}"; do
    [ -f "$nb" ] || { echo "⚠️  Omitido (no existe): $nb"; continue; }
    echo ""
    echo "======================================================"
    echo "Ejecutando: $nb"
    echo "======================================================"
    inicio=$(date +%s)
    if ! jupyter nbconvert --to notebook --execute "$nb" \
         --output "../05_Resultados/notebooks_ejecutados/$nb" \
         --ExecutePreprocessor.timeout=3600; then
        echo "❌ Falló en $nb"
        exit 1
    fi
    echo "✓ Completado en $(( $(date +%s) - inicio ))s"
done

echo ""
echo "######################################################"
echo "#  ✓ PIPELINE COMPLETO — $(( ($(date +%s) - total_inicio) / 60 )) minutos"
echo "######################################################"
echo ""
echo "Resultados en:"
echo "  05_Resultados/figuras/   → gráficos"
echo "  05_Resultados/tablas/    → CSVs"
echo "  05_Resultados/modelos/   → modelos entrenados"
echo ""
echo "Para ver el tablero:  cd 06_Tablero && streamlit run app.py"