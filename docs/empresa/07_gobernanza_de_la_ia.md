---
codigo: CV-CG-07
titulo: "Gobernanza de la IA en el proyecto: qué sistema de IA se usa, cómo se clasifica según el Reglamento europeo de IA, qué dato puede entrar en él y qué decide siempre una persona"
version: "1.1"
fecha: 2026-11-27
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Gobernanza de la IA

**En resumen.** El caso usa un asistente de IA para programar, calcular y redactar sobre datos de costes, sin
personas. Según el Reglamento europeo de IA es un uso de **riesgo mínimo**: no decide sobre personas ni habla con el
público. No tiene obligaciones específicas de ese reglamento, pero Coureval aplica igualmente cinco controles: solo la
IA autorizada, solo el dato que hace falta, cada cifra calculada con código y comprobada por dos vías, cada decisión
tomada por una persona y todo registrado.

## 1. El sistema de IA del caso

| Qué | Cómo es en el caso |
|---|---|
| Herramienta | un asistente de IA para programar, con asistentes de apoyo que leen y comprueban |
| Para qué se usa | escribir el código de carga, limpieza y cálculo; redactar borradores de documentos e informes; revisar lo hecho |
| Qué no hace | no decide ningún pedido, presupuesto ni inversión; no escribe en la contabilidad; no envía nada fuera |
| Sobre qué datos | costes, presupuestos, pedidos, proyectos, activos, consumos de materiales y el mayor de la financiera de Coureval, sin datos de personas |
| Quién lo despliega | Coureval, que lo usa bajo su autoridad; el analista es el usuario (Reglamento de IA, art. 3.4) |

## 2. La clasificación según el Reglamento de IA

El Reglamento (UE) 2024/1689 clasifica los sistemas por su riesgo. Coureval lo aplica con tres preguntas:

| Pregunta | Respuesta para el caso |
|---|---|
| ¿Decide o evalúa sobre personas? | No. Calcula costes y desviaciones de centros, proyectos y obras |
| ¿Habla con el público o genera contenido que se publica? | No. Lo que produce lo revisa y lo firma el equipo |
| ¿Es un proceso interno sin impacto externo directo? | Sí |

**Clasificación: riesgo mínimo.** No es alto riesgo: los usos de alto riesgo del anexo III incluyen, entre otros, el
empleo y la gestión de personal; aquí nadie es seleccionado, evaluado ni sancionado. Tampoco es de riesgo limitado,
cuyas obligaciones de transparencia (art. 50) se aplican cuando una persona interactúa con la IA sin saberlo.

**Lo que reabriría la clasificación:**

- que el sistema empiece a evaluar el rendimiento de un responsable de centro o de un operario a partir de sus
  desviaciones o de sus horas, que se acercaría a la gestión de personal;
- que el paquete se publique fuera de la empresa generado por la IA sin revisión;
- que se carguen datos de personas.

Las reglas de negocio (D15) dicen a quién se explica cada parte de la desviación, por su cargo: el precio, a compras;
la cantidad, al responsable del centro. El sistema no puntúa, no ordena ni compara a las personas que ocupan esos
cargos. Si lo hiciera, se reabre la clasificación.

**El calendario del reglamento, por si cambia la clasificación:** el Reglamento (UE) 2026/1744 lo modificó con
efectos desde el 27/07/2026. Según el resumen de la Comisión, las obligaciones de alto riesgo del anexo III se aplican
desde el 2 de diciembre de 2027 y las de transparencia desde el 2 de agosto de 2026.

## 3. Alfabetización en IA

El art. 4 del reglamento pide que quien despliega la IA se ocupe de que su personal sepa usarla. Tras la modificación
de 2026, según su considerando 8, se habla de «apoyar» esa formación. En Coureval se cubre con este documento, con la
política del apartado 4 y con la regla de que todo lo que produce la IA lo revisa una persona que entiende el cálculo.

## 4. La política de uso en el caso

- **Solo la IA autorizada por la empresa,** con su cuenta. Nunca una cuenta personal con datos de Coureval.
- **Solo el dato que hace falta.** Antes de pasar un dato a la IA, la pregunta es si lo necesita para la tarea.
- **Qué dato puede entrar en qué herramienta:**

| Dato | Herramientas corporativas | IA autorizada | IA no autorizada | Repositorio público |
|---|---|---|---|---|
| costes, presupuestos, pedidos y activos (confidencial) | sí | sí | no | solo agregados, con permiso |
| estructura de centros y plan de cuentas (interna) | sí | sí | no | con permiso |
| datos de personas (restringida) | solo el sistema autorizado | no | no | no |
| credenciales y claves | no | no | no | no |

- **Lo que nunca entra en un modelo:** credenciales, contraseñas, claves de acceso y datos de personas.

## 5. Qué decide siempre una persona

| Decisión | Quién la toma | Cómo se garantiza |
|---|---|---|
| aprobar o parar un pedido | el responsable del centro y, si deja el disponible en negativo, la dirección financiera | la IA solo propone la lista; no tiene acceso al ERP |
| aprobar un presupuesto o una inversión | la dirección | la IA presenta las cifras y su sensibilidad |
| cambiar una regla o un punto de corte | la dirección financiera | el cambio entra por el historial de las reglas |
| dar por buena una cifra | control de gestión | ninguna cifra sale sin cuadrar por dos vías |
| corregir una imputación errónea que salga de la conciliación (D14) | el responsable del centro, con control de gestión | la IA solo propone la clase de cada diferencia |
| aprobar un documento | quien figura en el campo `aprueba` de su cabecera | ningún documento pasa de borrador sin esa aprobación |
| publicar o enviar algo fuera | la dirección | puerta explícita antes de cada envío |

## 6. Los controles técnicos

- **Las cifras las calcula el código, no el modelo.** El modelo escribe el código; el código calcula; el resultado se
  comprueba por una segunda vía, como SQL frente a DAX.
- **Los datos de origen no se tocan.** `data/raw/` es de solo lectura y cada cambio va al registro de transformaciones.
- **La IA solo ve los datos entregados.** No tiene acceso a resultados esperados ni a otras fuentes del ERP. Si los
  tuviera, el análisis encontraría lo que ya sabe en vez de lo que dicen los datos.
- **Revisión independiente:** un revisor que no ha intervenido en el trabajo revisa los pasos de mayor riesgo antes de
  darlos por buenos.

## 7. Qué queda registrado

Cada decisión de la dirección, en el registro de decisiones del proyecto; cada cambio a los datos, en el registro de
transformaciones; cada informe, con su sello de carga. Así se puede reconstruir qué hizo la IA, con qué datos y quién
lo aprobó.

## 8. Límites y puntos abiertos

- Este documento es orientación, no asesoramiento jurídico.
- El texto oficial del anexo III y del art. 4 modificado del Reglamento de IA no se ha leído: lo que se dice de ellos
  sale del resumen de la Comisión y de los considerandos.
- Qué herramienta de IA autoriza Coureval y con qué contrato: lo decide su departamento de sistemas y se pregunta el
  primer día.

## Fuentes

- Reglamento (UE) 2024/1689, de inteligencia artificial: arts. 3.4, 4 y 50 y anexo III.
- Reglamento (UE) 2026/1744, que lo modifica; el resumen de la Comisión Europea sobre su calendario.
- `06_gobernanza_del_dato.md`: los niveles de la información.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | revisado y aprobado por la dirección financiera: D15 no evalúa a personas; la corrección de la conciliación la decide una persona; las tablas nuevas |
