2.2 Las 4 decisiones que debes tomar al terminar

Escríbelas en 07_Documentacion/02_hallazgos_perfilamiento.md. Son los supuestos que la prueba te exige documentar, y son de las cosas que más preguntan en la sustentación.

1. Ventana temporal. Si las tablas cubren rangos distintos, usa la intersección. Además, define ya la partición temporal que usarás en el modelo: "los últimos N meses se reservan como periodo de observación del resultado, y los anteriores se usan para construir variables". Esto evita fuga de información (data leakage): predecir el futuro usando datos del futuro. Es el error más común y el que más rápido detecta un evaluador.

2. Saldos negativos. En crean_aho_cte son legítimos (sobregiro). En inversión, no. Sugerencia: en tablas de inversión, tratar negativos como cero y registrar cuántos casos fueron.

3. Clientes huérfanos. Recomendación: excluirlos del modelo (sin atributos sociodemográficos no aportan) pero reportar cuántos son. Excluir sin contar es un error; excluir contando es una decisión.

4. Definición de "cliente". Confirma que la unidad de análisis es numero_id y que es único en el maestro.