# Modelo conceptual y esquema de operación

## 1. Arquitectura de datos

```mermaid
flowchart LR
    subgraph B["🥉 BRONZE — Fuentes"]
        A1[(clientes)]
        A2[(ahorros/corriente)]
        A3[(bolsillos)]
        A4[(fiducuenta)]
        A5[(CDT / inv. virtual)]
        A6[(invesbot)]
        A7[(estimador ingresos)]
    end

    subgraph S["🥈 SILVER — Integración"]
        V["Vista unificada de saldos<br/>fuente | fecha | id | producto | saldo"]
    end

    subgraph G["🥇 GOLD — ABT"]
        T["Tabla analítica<br/>1 fila por cliente<br/>860.223 × 90 variables"]
    end

    subgraph M["🤖 MODELOS"]
        M1["Propensión<br/>AUC 0,942"]
        M2["Monto<br/>R² 0,467"]
        M3["Segmentación<br/>5 clusters"]
    end

    subgraph C["📊 CONSUMO"]
        C1["Tablero"]
        C2["Listas priorizadas"]
        C3["Dimensionamiento"]
    end

    A2 & A3 & A4 & A5 & A6 --> V
    V --> T
    A1 & A7 --> T
    T --> M1 & M2 & M3
    M1 & M2 & M3 --> C1 & C2 & C3
```

## 2. Flujo de decisión comercial

```mermaid
flowchart TD
    I[Cliente en la base] --> D1{¿Tiene productos<br/>de inversión?}
    D1 -->|Sí| P1["Ruta MIGRACIÓN<br/>219.605 clientes"]
    D1 -->|No| D2{¿Saldo transaccional<br/>relevante?}
    D2 -->|Sí| P2["Ruta CONVERSIÓN<br/>266.967 clientes"]
    D2 -->|No| P3["Ruta NUTRICIÓN<br/>Vinculación previa"]

    P1 --> S1{Score ≥ percentil 80}
    S1 -->|Sí| A1["🎯 P1 — Contacto directo<br/>Mensaje: mismo producto, mejor canal"]
    S1 -->|No| A2["P2 — Campaña digital"]

    P2 --> S2{Saldo en top 3 deciles}
    S2 -->|Sí| A3["🎯 Conversión asistida<br/>Mensaje: educativo, montos bajos"]
    S2 -->|No| A4["Contenido educativo masivo"]

    P3 --> A5["Excluir del lanzamiento"]

    A1 & A3 --> R["Registro de resultado<br/>→ realimenta el modelo"]
```

## 3. Aporte a los procesos CREAN

| Proceso CREAN | Cómo lo soporta la solución |
|---|---|
| **Afiliar / Desafiliar** | Listas priorizadas P1–P4 que enfocan el esfuerzo de afiliación en el 20% con 93% de la oportunidad |
| **Gestionar el uso del servicio** | Segmentación define journeys diferenciados: migración (baja fricción) vs conversión (educativo) |
| **Administrar información** | Modelo Bronze/Silver/Gold con diccionario de datos y trazabilidad de las 90 variables |
| **Monitorear el servicio** | Métricas de desempeño del modelo (AUC, lift, drift) integrables al tablero de seguimiento |
| **Gestionar ingresos y gastos** | Dimensionamiento por escenarios alimenta la proyección de ingresos por comisión |
| **Conciliar transacciones** | Los saldos estimados sirven de referencia para validar volúmenes reales vs proyectados |
| **Administrar el servicio** | Reentrenamiento y recalibración periódica como parte de los ANS del producto |

## 4. Esquema de operación

```mermaid
flowchart LR
    subgraph MENSUAL["Ciclo mensual"]
        E1["Extracción<br/>fuentes core"] --> E2["ETL<br/>Bronze→Silver→Gold"]
        E2 --> E3["Scoring<br/>modelos vigentes"]
        E3 --> E4["Publicación<br/>tablero + listas"]
    end

    subgraph TRIMESTRAL["Ciclo trimestral"]
        R1["Evaluación<br/>de desempeño"] --> R2{¿Degradación<br/>> 10%?}
        R2 -->|Sí| R3["Reentrenamiento"]
        R2 -->|No| R4["Mantener modelo"]
        R3 --> R5["Validación y<br/>despliegue"]
    end

    E4 --> F["Resultados<br/>comerciales reales"]
    F --> R1
    R5 -.-> E3
```

### Actores y responsabilidades

| Actor | Responsabilidad |
|---|---|
| Equipo de datos | ETL, calidad de fuentes, disponibilidad de la ABT |
| Equipo analítico | Modelos, calibración, monitoreo de desempeño |
| Equipo comercial | Ejecución sobre listas, registro de resultados |
| Producto CREAN | Definición de umbrales, escenarios y priorización estratégica |

### Puntos de decisión

1. **Umbral de contacto** — hoy percentil 80; ajustable según capacidad comercial.
2. **Factor de captura** — supuesto 25%; se recalibra con datos reales tras el lanzamiento.
3. **Disparador de reentrenamiento** — caída de AUC superior al 10% o cambio estructural en las fuentes.

## 5. Evolución prevista

| Fase | Momento | Acción |
|---|---|---|
| 1 | Pre-lanzamiento | Modelo proxy con Invesbot (actual) |
| 2 | Mes 1–3 | Registro de adopción real; primera recalibración del factor de captura |
| 3 | Mes 4–6 | Reentrenamiento con la variable objetivo real; se abandona el proxy |
| 4 | Mes 7–12 | Modelo de monto con datos reales; incorporación de variables de uso de la App |