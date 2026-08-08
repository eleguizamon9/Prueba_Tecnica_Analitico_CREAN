# Guion de sustentación — 20 minutos

> Documento de preparación personal. Cifras verificadas contra los resultados del análisis.

## Distribución del tiempo

| Bloque | Min | Acumulado | Apoyo visual |
|---|---:|---:|---|
| 1. El reto y la decisión metodológica | 2 | 2 | — |
| 2. Datos y arquitectura | 3 | 5 | Diagrama Bronze/Silver/Gold |
| 3. Hallazgos | 4 | 9 | `caracterizacion_base.png` |
| 4. Modelos | 4 | 13 | `curva_captura.png` |
| 5. Dimensionamiento | 4 | 17 | `dimensionamiento_negocio.png` |
| 6. Operación en CREAN | 2 | 19 | Diagrama de procesos |
| 7. Cierre | 1 | 20 | — |

---

## Bloque 1 — El reto (2 min)

**Abrir con la tensión, no con el proceso.**

> "El reto pedía identificar quién adoptaría la App y cuánto invertiría. Lo primero que
> encontré es que **esa variable no existe**: la App no se ha lanzado, no hay adoptantes
> que estudiar.
>
> Así que la primera decisión fue metodológica: usar **Invesbot** como proxy de adopción,
> por ser el producto existente más parecido a lo que se quiere lanzar — inversión
> digital, guiada y automatizada. Todo lo que sigue descansa sobre ese supuesto, y lo
> declaro desde el inicio."

**Puntos a cubrir:**
- El objetivo no existe → hay que construirlo
- Por qué Invesbot y no Fiducuenta o CDT
- Anticipar: "esto tiene limitaciones y las voy a nombrar al final"

---

## Bloque 2 — Datos y arquitectura (3 min)

> "Recibí 7 bases SQLite independientes con 6,6 millones de registros. Las integré con
> una arquitectura de tres capas.
>
> **Bronze:** las fuentes originales, inmutables. Nunca las modifiqué, para conservar
> trazabilidad al origen.
>
> **Silver:** una vista SQL que unifica las cinco tablas de saldos bajo un esquema común.
> Usé `ATTACH DATABASE` de SQLite, que permite hacer consultas entre archivos distintos
> como si fueran una sola base. La dejé como vista y no como tabla para no duplicar
> 5 millones de registros en disco.
>
> **Gold:** la tabla analítica, una fila por cliente. 860.223 clientes por 90 variables.
>
> Validé integridad referencial: 100% de cobertura entre las tablas de producto y el
> maestro de clientes, cero registros huérfanos."

**Si preguntan por el volumen:** la agregación se hace en SQL antes de traer datos a
Python, para no cargar millones de filas en memoria.

---

## Bloque 3 — Hallazgos (4 min)

> "De 860 mil clientes, solo 5.214 usan Invesbot: **0,6%**. Pero no están distribuidos
> al azar.
>
> La tasa de adopción sube de 0,00% con cero productos a **3,01% con cuatro productos**.
> Es perfectamente monotónica. Y el salto más grande está entre uno y dos productos:
> se multiplica por 27.
>
> Esto significa que la barrera no es la falta de dinero, es la **monoproductividad**.
> De hecho, la variable más importante del modelo no es el ingreso ni el patrimonio:
> es cuántos productos tiene el cliente."

**Segundo hallazgo — la escalera:**

> "Validé que existe una progresión de sofisticación. El lift crece con el nivel del
> producto: quien tiene Bolsillos es 2,5 veces más propenso; quien tiene Fiducuenta,
> 3,6 veces; quien tiene CDT o Inversión Virtual, 4,6 veces.
>
> Y hay una brecha clara: 84.104 clientes tienen CDT, pero solo 5.214 llegaron a Invesbot.
> Ese desplome de 16 veces es la oportunidad más directa para la App."

**Tercer hallazgo — contraintuitivo:**

> "Los rangos de edad 65+ y 50-65 están entre las diez variables más relevantes, por
> encima del ingreso mensual. La App tiene mercado en clientes mayores con capital
> acumulado, no solo en jóvenes digitales."

---

## Bloque 4 — Modelos (4 min)

> "Construí dos modelos. El primero estima la **probabilidad de adopción**.
>
> Entrené un baseline con regresión logística y un modelo de gradient boosting. El
> baseline da AUC de 0,918; el modelo final, **0,942**. Presento ambos porque sin
> comparación una métrica no significa nada.
>
> La clase positiva es 0,6%, así que la *accuracy* no sirve: un modelo que diga
> 'nadie adopta' acierta el 99,4% y es inútil. Uso PR-AUC, que pasa de 0,066 a **0,145**
> — 24 veces mejor que el azar.
>
> Validación cruzada de 5 folds: 0,119 con desviación de 0,008. El modelo es estable."

**Mostrar la curva de captura:**

> "Pero la métrica que importa al negocio es esta: **contactando el 10% mejor priorizado
> capturo el 78,5% de los adoptantes. Con el 20%, el 93%.**
>
> En términos operativos: puedo reducir el esfuerzo comercial en un 80% y conservar
> prácticamente toda la oportunidad."

**Segundo modelo:**

> "El segundo estima el **monto potencial**. Como la App no existe, lo entrené sobre
> clientes que ya invierten, para aprender qué monto corresponde a cada perfil. R² de
> 0,467 en escala logarítmica.
>
> Es un modelo que sirve para **ordenar clientes y dimensionar agregados**, no para
> prometer el monto de un cliente individual. Lo declaro como limitación."

**Sobre fuga de información (mencionarlo proactivamente):**

> "Excluí todas las variables derivadas de Invesbot del modelo de adopción, y todas las
> de Fiducuenta y CDT del modelo de monto. Sin eso, el modelo se predeciría a sí mismo.
> Lo verifiqué en la importancia de variables: ninguna variable de fuga aparece."

---

## Bloque 5 — Dimensionamiento (4 min)

**El bloque diferenciador. No apurarlo.**

> "El escenario base proyecta **$9.233 millones** contactando al 20% de la base.
> Presento tres escenarios porque el factor de captura es un supuesto, no un dato:
> conservador 10%, base 25%, optimista 40%.
>
> Pero al desagregar aparece algo importante: **el 99% de ese volumen viene de clientes
> que ya invierten.**"

**Pausa. Esto es lo que hay que dejar aterrizar.**

> "Esto es en parte un artefacto metodológico: el modelo aprende de quienes ya invierten,
> así que subestima estructuralmente a quienes nunca lo han hecho.
>
> Pero también es una advertencia real de negocio: sin una estrategia deliberada de
> conversión, la App migraría clientes en lugar de crear negocio nuevo.
>
> Por eso cuantifiqué la otra cara con una metodología independiente, basada en saldos
> observados y no en propensión estimada: **80.090 clientes mantienen $750 mil millones
> quietos en cuentas transaccionales, sin ningún producto de inversión.**
>
> **Capturar el 1% de ese saldo equivale a toda la proyección del modelo** — y a
> diferencia de la migración, sería crecimiento neto. Para un equipo que se llama
> Creación y Aceleración de Nuevos Negocios, ahí está el mandato."

**Cerrar con las dos estrategias:**

> "Esto define dos rutas comerciales distintas:
>
> **Migración** — clientes que ya invierten. Baja fricción, ticket alto, resultado rápido.
> El mensaje es 'haz desde la app lo que ya haces'.
>
> **Conversión** — clientes con liquidez que nunca invirtieron. Ticket menor, requiere
> acompañamiento educativo, pero es crecimiento neto.
>
> No son el mismo cliente ni el mismo mensaje."

---

## Bloque 6 — Operación en CREAN (2 min)

> "La solución opera en dos ciclos.
>
> **Mensual:** extracción de fuentes, ETL de Bronze a Gold, scoring y publicación de
> listas priorizadas y tablero.
>
> **Trimestral:** evaluación de desempeño. Si el AUC cae más de 10%, se dispara
> reentrenamiento.
>
> Aporta directamente a varios procesos CREAN: **Afiliar** recibe listas priorizadas;
> **Gestionar el uso del servicio** recibe la segmentación para journeys diferenciados;
> **Administrar información** queda cubierto por el modelo de datos con diccionario y
> trazabilidad; **Monitorear** se apoya en las métricas del modelo."

**El punto que suma más:**

> "Y algo importante: este modelo es una **solución de arranque**. Está construido sobre
> un proxy porque no hay alternativa antes del lanzamiento. En los primeros tres meses
> se recalibra el factor de captura con adopción real; entre el mes 4 y 6 se reentrena
> con la variable objetivo verdadera y se abandona el proxy."

---

## Bloque 7 — Cierre (1 min)

> "Tres recomendaciones concretas:
>
> **Uno.** Arrancar con el segmento P1 para validar el producto con usuarios de baja
> fricción.
>
> **Dos.** Diseñar un journey separado y educativo para conversión, que es donde está
> el crecimiento neto.
>
> **Tres.** Establecer el corte comercial en el 20% de la base. Del 30% al 100% se agrega
> menos del 2% del volumen.
>
> Y una advertencia honesta: este modelo debe reemplazarse en seis meses con datos reales
> de adopción."

---

## Preguntas difíciles — respuestas preparadas

**"¿Por qué Invesbot y no otro producto?"**
Es el único producto digital de inversión guiada. Fiducuenta o CDT capturarían "invierte",
no "invierte digitalmente de forma guiada", que es lo que hará la App.

**"AUC de 0,94 con 0,6% de positivos, ¿no hay fuga?"**
Excluí todas las variables derivadas de Invesbot y lo verifiqué: ninguna aparece en el
top 20 de importancia. Además, el PR-AUC es 0,145 — con fuga real estaría cerca de 0,9.

**"¿Por qué no reportan accuracy?"**
Con 0,6% de positivos, predecir "nadie adopta" da 99,4% de accuracy y cero valor
comercial. Uso PR-AUC y lift, que sí reflejan utilidad.

**"El R² de 0,47 es bajo."**
Correcto, y lo declaro. Explica cerca de la mitad de la variación del monto. Sirve para
ordenar y dimensionar, no para prometer montos individuales. La otra mitad depende de
decisiones personales que ningún dato del banco captura.

**"¿De dónde sale el 25% de captura?"**
Es un supuesto, no un dato. Por eso presento tres escenarios y el tablero permite ajustar
el parámetro en vivo. Es la variable que el negocio debe definir.

**"¿Cuánto de ese volumen es plata nueva?"**
Del modelo, casi nada: 99% es migración. El crecimiento neto está en la oportunidad de
conversión, que cuantifico aparte con saldos observados justamente porque el modelo no
puede verla.

**"¿Por qué no probaste XGBoost o deep learning?"**
Con dos días, prioricé un flujo completo y validado sobre optimizar métricas. Para datos
tabulares, gradient boosting es competitivo con XGBoost, y las redes neuronales rara vez
superan a los árboles en este tipo de problema.

**"¿Por qué las probabilidades están calibradas?"**
El entrenamiento con ponderación de clases infla las probabilidades predichas. Apliqué
una calibración por constante para que el agregado iguale la tasa base observada. El
ordenamiento no cambia — el lift es el mismo — pero la escala pasa a ser interpretable.

**"¿Qué harías con más tiempo?"**
Validación temporal real separando ventanas de observación y desempeño; probar modelos
de supervivencia para el tiempo hasta la adopción; y un análisis de elasticidad del
monto mínimo de entrada, que probablemente es la palanca más fuerte para conversión.

---

## Recordatorios para el día

- [ ] Ensayar en voz alta al menos una vez, cronometrado
- [ ] Tener el tablero corriendo antes de empezar (`streamlit run app.py`)
- [ ] Mover los filtros del tablero en vivo si hay oportunidad
- [ ] Repo abierto en otra pestaña
- [ ] No leer el guion — usarlo solo como estructura
- [ ] Si algo falla técnicamente, seguir con las capturas del README

**Regla de oro:** si queda poco tiempo, sacrificar los bloques 2 y 6. Nunca el 5.