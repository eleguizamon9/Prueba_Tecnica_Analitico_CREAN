# Prueba Técnica CREAN — App de Inversiones

Solución analítica para identificar los clientes con mayor probabilidad de adoptar la
nueva App de inversiones de CREAN y estimar el volumen que podrían canalizar en 12 meses.

> **Notación:** cifras en pesos colombianos (COP). MM = millones.

---

## 🎯 Resumen ejecutivo

Se integraron 7 fuentes financieras (6,6 millones de registros) en un modelo de datos
analítico de **860.223 clientes**, sobre el cual se construyeron dos modelos: uno de
propensión a la adopción y otro de estimación del monto potencial.

**Resultados principales:**

| Indicador | Valor |
|---|---|
| Clientes analizados | 860.223 |
| Capacidad de discriminación (ROC-AUC) | 0,942 |
| Concentración de adoptantes en el decil superior | 78,5% |
| Captura al contactar el 20% de la base | 93% |
| Volumen proyectado a 12 meses (escenario base) | $9.233 MM |
| **Saldo ocioso sin invertir (oportunidad no capturada)** | **$804.000 MM** |

**Conclusión central:** la priorización permite reducir el esfuerzo comercial en un 80%
conservando el 93% de la oportunidad. Sin embargo, el 99% del volumen proyectado
corresponde a migración de clientes que ya invierten. El verdadero espacio de creación
de negocio está en 80.090 clientes que mantienen $750.000 MM quietos en cuentas
transaccionales: capturar apenas el 1% de ese saldo equivale a toda la proyección del modelo.

![Dimensionamiento](05_Resultados/figuras/dimensionamiento_negocio.png)

---

## 📊 Hallazgos

### 1. La multiproductividad predice mejor que el patrimonio

La tasa de adopción crece de forma monotónica con el número de productos: de 0,00% con
cero productos a 3,01% con cuatro. El salto más grande ocurre al pasar de 1 a 2 productos
(×27), lo que identifica la monoproductividad como la barrera principal.

`n_productos` resultó la variable más importante del modelo, por encima de ingresos y patrimonio.

### 2. Existe una escalera de sofisticación financiera

| Producto | Penetración | Lift entre adoptantes |
|---|---:|---:|
| Ahorros / Corriente | 55,3% | 1,7x |
| Bolsillos | 30,3% | 2,5x |
| Fiducuenta | 21,0% | 3,6x |
| CDT / Inversión Virtual | 9,8% | 4,6x |
| Invesbot | 0,61% | — |

El lift crece con el nivel de sofisticación: cuanto más avanzado el producto, mejor discrimina.

![Caracterización](05_Resultados/figuras/caracterizacion_base.png)

### 3. La edad no es una barrera

Los rangos 65+ y 50-65 están entre las diez variables más relevantes, por encima del
ingreso mensual. La App tiene mercado en clientes mayores con capital acumulado.

---

## 🤖 Modelos

### Adopción (clasificación)

**Variable objetivo:** al no existir la App, se usó el uso de **Invesbot** como proxy
—el producto existente más análogo: inversión digital, guiada y automatizada—.
Todas las variables derivadas de Invesbot se excluyeron para prevenir fuga de información.

| Métrica | Baseline (logística) | Gradient Boosting |
|---|---:|---:|
| ROC-AUC | 0,918 | **0,942** |
| PR-AUC | 0,066 | **0,145** |
| CV PR-AUC (5 folds) | — | 0,119 ± 0,008 |

Clase positiva: 0,61%. Se aplicó ponderación de clases y posterior calibración para que
el agregado de probabilidades iguale la tasa base observada.

![Evaluación](05_Resultados/figuras/evaluacion_modelo.png)

### Eficiencia comercial

![Curva de captura](05_Resultados/figuras/curva_captura.png)

| Decil | Tasa | Lift | Captura acumulada |
|---:|---:|---:|---:|
| 1 | 4,76% | 7,85x | 78,5% |
| 2 | 0,90% | 1,49x | 93,4% |
| 3 | 0,32% | 0,53x | 98,7% |

### Monto potencial (regresión)

Entrenado sobre clientes con saldo de inversión activo, en escala logarítmica.

| Métrica | Valor |
|---|---|
| R² (log) | 0,467 |
| CV R² | 0,467 ± 0,004 |

El modelo sirve para **ordenar y dimensionar agregados**, no para estimar el monto de un
cliente individual.

![Importancia](05_Resultados/figuras/importancia_variables.png)

---

## 💰 Dimensionamiento

| Escenario | Cobertura | Clientes | Adoptantes | Volumen |
|---|---:|---:|---:|---:|
| Conservador (10%) | 20% | 172.044 | 418 | $3.693 MM |
| **Base (25%)** | **20%** | **172.044** | **1.046** | **$9.233 MM** |
| Optimista (40%) | 20% | 172.044 | 1.674 | $14.772 MM |

Ampliar la cobertura del 30% al 100% agrega menos del 2% de volumen.

---

## 🖥️ Tablero

![Tablero](05_Resultados/figuras/tablero_principal.png)
![Lista priorizada](05_Resultados/figuras/tablero_lista.png)

```bash
cd 06_Tablero && streamlit run app.py
```

---

## 🏗️ Arquitectura

Modelo por capas Bronze / Silver / Gold. Las fuentes originales permanecen inmutables;
la integración se realiza con SQL sobre SQLite usando `ATTACH DATABASE`, y la capa
analítica se materializa en una tabla de una fila por cliente.

Ver diagramas completos en [`07_Documentacion/09_modelo_operativo.md`](07_Documentacion/09_modelo_operativo.md).

| Carpeta | Contenido |
|---|---|
| `01_Prueba/` | Enunciado original |
| `02_Datos/` | Fuentes SQLite (solo lectura) |
| `03_Notebooks/` | Desarrollo analítico, en orden numérico |
| `05_Resultados/` | Figuras, tablas y modelos entrenados |
| `06_Tablero/` | Aplicación Streamlit |
| `07_Documentacion/` | Modelo conceptual, diccionario de datos, supuestos |

---

## 📌 Supuestos y limitaciones

| # | Supuesto |
|---|---|
| S1 | Adopción aproximada mediante el uso de Invesbot |
| S2 | El monto invertido en productos actuales predice el monto en la App |
| S3 | Factor de captura entre 10% y 40%; escenario base 25% |
| S4 | Horizonte de 12 meses sin crecimiento de la base |
| S5 | Probabilidades calibradas al agregado observado |

**Limitaciones reconocidas:**

- La App no existe: no hay validación temporal real de la adopción.
- El modelo de monto se entrena sobre quienes ya invierten, por lo que **subestima
  estructuralmente** el potencial de quienes nunca han invertido. Por eso la oportunidad
  de conversión se cuantifica con una metodología independiente, basada en saldos observados.
- Los datos presentan topes artificiales (máximos exactamente redondos) y truncamiento a
  1.000.000 de registros en cuatro tablas, consistente con un conjunto sintético.
- Los datos son eventos dispersos, no un panel mensual regular; las variables de frecuencia
  tienen menor poder predictivo que las de nivel.

---

## ⚙️ Reproducción

### Pipeline completo

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run_pipeline.sh
```

Ejecuta los 8 notebooks en orden, cada uno en un proceso independiente. Las versiones
con salidas quedan en `05_Resultados/notebooks_ejecutados/`.

Tiempo aproximado: 20–40 minutos según el equipo.

### Ejecución interactiva

```bash
jupyter lab
```

Ejecutar los notebooks de `03_Notebooks/` en orden numérico.

### Tablero

```bash
cd 06_Tablero && streamlit run app.py
```