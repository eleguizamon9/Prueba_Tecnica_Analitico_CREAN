
# Dimensionamiento de la oportunidad — App de Inversiones CREAN

## Cifras principales (escenario base: 25% de captura)

| Indicador | Valor |
|---|---|
| Universo analizado | 860,223 clientes |
| Clientes prioritarios (P1) | 43,012 (5.0%) |
| Clientes prioritarios (P1+P2) | 172,045 (20.0%) |
| Volumen esperado 12 meses | $10,278 millones COP |
| Concentración en P1 | 90.6% del volumen |

## Eficiencia comercial
- El decil de mayor propensión concentra el 78,5% de los adoptantes.
- Contactar al 20% priorizado captura el 93% de la oportunidad.
- Ampliar del 30% al 100% de cobertura agrega menos del 2% de volumen.

## Dos estrategias diferenciadas

**1. Migración digital (P1 — 43,012 clientes)**
Inversionistas consolidados que ya usan productos de inversión. Baja fricción.
Riesgo: canibalización de productos existentes. Métrica clave: volumen incremental.

**2. Conversión de ahorradores (P2 — 129,033 clientes)**
Clientes con liquidez que nunca han invertido. Ticket menor, crecimiento neto.
Requiere acompañamiento educativo y montos mínimos bajos.

## Oportunidad de conversión (no capturada por el modelo)

El modelo de monto se entrena sobre clientes que ya invierten, por lo que subestima
estructuralmente el potencial de quienes nunca lo han hecho. Una estimación
complementaria basada en saldos observados muestra:

- 266.967 clientes sin ningún producto de inversión mantienen saldo transaccional.
- Saldo agregado: $804 mil millones. Saldo mediano: $420.000.
- Capturar el 1% de ese saldo equivale a ~$8.040 millones, comparable al volumen
  total proyectado por migración.

Se recomienda tratar esta oportunidad con una estrategia comercial y un modelo
analítico independientes, calibrados tras el lanzamiento con datos reales de adopción.

## Recomendaciones
1. Lanzar con P1 para validar el producto con usuarios de baja fricción.
2. Diseñar un journey diferenciado para P2, con foco educativo.
3. Punto de corte comercial en el 20% de la base; más allá el retorno es marginal.
4. Priorizar clientes con Fiducuenta activa: predictor de producto más fuerte.
5. No excluir por edad: los rangos 50-65 y 65+ están entre los predictores más relevantes.

## Supuestos
- S1: el monto invertido en productos actuales predice el monto en la App.
- S2: factor de captura entre 10% y 40%; escenario base 25%.
- S3: horizonte de 12 meses sin crecimiento de la base.
- S4: proxy de adopción = uso de Invesbot (producto análogo más cercano).
- S5: probabilidades calibradas para que el agregado iguale la tasa base observada.

## Limitaciones
- La App no existe: no hay validación temporal real de la adopción.
- Los datos presentan topes artificiales, propios de un conjunto sintético.
- El modelo de monto tiene R² de 0,47: sirve para ordenar y dimensionar agregados,
  no para prometer el monto de un cliente individual.
