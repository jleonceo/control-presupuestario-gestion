---
codigo: CV-CG-08
titulo: "Protección de datos en el proyecto: qué columnas tocarían a una persona si los datos fueran reales, por qué el proyecto no trata datos personales y qué se haría si los tuviera"
version: "1.1"
fecha: 2026-11-27
estado: aprobado por la dirección financiera el 27/11/2026
clasificacion: uso interno
elabora: equipo de análisis de datos
revisa: control de gestión
aprueba: dirección financiera
---

# Protección de datos

**En resumen.** Los datos del caso son fabricados y no corresponden a ninguna persona, así que el caso no trata datos
personales y el RGPD no se aplica a ellos. Aun así, tres columnas tocarían a personas si Coureval fuera real: el
código de los clientes particulares, el código de los comerciales y el cargo de cada responsable de centro. El texto
libre de los apuntes también podría, si alguien escribiera un nombre. Este documento dice por qué y qué se haría con
ellas, para que el método valga el día que los datos sean de verdad.

## 1. La regla

Un dato es personal si ayuda a reconocer a una persona, directamente o combinado con otros (RGPD, art. 4.1). Un
código no lo convierte en anónimo: si alguien en la empresa guarda la tabla que traduce el código a un nombre, el dato
está **seudonimizado** y sigue dentro del reglamento (art. 4.5). Solo lo anónimo de verdad, que nadie puede volver a
asociar a una persona, queda fuera (considerando 26).

## 2. Qué columna tocaría a una persona

| Tabla y columna | Qué guarda | ¿Persona si los datos fueran reales? | Por qué |
|---|---|---|---|
| `clientes.cliente` y `obras_solares.cliente` | código del cliente | sí, en los particulares | el ERP real guarda a quién corresponde cada código: dato seudonimizado. Con la fecha y la potencia de la obra, un particular se podría reconocer |
| `comerciales.comercial` y `obras_solares.comercial` | código del comercial | sí | es un trabajador; sus ventas, sus descuentos y sus márgenes hablan de su desempeño |
| `centros_coste.responsable` | cargo del responsable | sí, indirectamente | cada cargo lo ocupa una sola persona: «jefe de molienda» identifica a alguien |
| `clientes.tipo_cliente` | particular o empresa | no por sí sola | ayuda a distinguir qué códigos son de personas |
| `proveedores.nombre` | nombre genérico | no | son empresas |
| `extracto_sap.texto` y `mayor_contable.texto` | texto libre del apunte | puede, si alguien escribe un nombre | en el caso son textos de plantilla, sin nombres: medido el 27/11/2026 sobre sus 5.358 y 10 valores distintos. Con datos reales se revisan antes de cargarlos |
| todo lo demás | costes, pedidos, activos, presupuesto, actividad, consumos y el mayor de la financiera | no | no se refiere a ninguna persona |

En el caso, los códigos no tienen tabla de correspondencia y los cargos no tienen nombre detrás. Por eso no son datos
personales.

## 3. Lo que hace el caso para no rozarlos

- **No se analiza a ninguna persona.** El margen y las horas se estudian por obra, por tamaño y por mes, no por
  comercial ni por operario. Un análisis por comercial sería evaluar a un trabajador. Eso pide otra base legal,
  informar a la plantilla y, si lo hiciera una IA, podría acercar el sistema a los usos de alto riesgo del Reglamento
  de IA (ver `07_gobernanza_de_la_ia.md`).
- **Los responsables aparecen como cargo** en los informes, nunca con nombre.
- La desviación se reparte por cargo: las reglas de negocio (D15) la explican a compras o al responsable del
  centro, sin nombre y sin evaluar a la persona (ver `07_gobernanza_de_la_ia.md`).
- **El paso 2a del método**, proteger los datos personales antes de que la IA los abra, no se aplica: no hay original
  ni clave que guardar aparte. Queda escrito aquí como decisión del caso.

## 4. Qué se haría si los datos fueran reales

Siguiendo el procedimiento común de protección de datos del proyecto:

1. **Inventario de campos sin ver los valores:** las columnas del apartado 2.
2. **Técnica por campo, con su porqué y aprobada por la persona responsable:**
   - clientes particulares: seudonimizar con una clave nueva que solo guarda la empresa, o agregar por tramo de
     potencia y mes si la pregunta no necesita el cliente;
   - comerciales: no entrar en el análisis, o seudonimizar y no presentar resultados por persona;
   - responsables: sustituir el cargo por el código del centro en todo lo que sale.
3. **Comprobar que funciona:** se buscan los valores originales en lo protegido y no puede aparecer ninguno.
4. **Original y clave, guardados aparte,** fuera del alcance de la IA; a `data/raw/` solo llega lo protegido.
5. **Base legal y deber de informar:** los datos de clientes se tratarían por la ejecución del contrato de la obra; los
   de los trabajadores, por la relación laboral. Antes de cualquier uso nuevo, como analizar a los comerciales, se
   consultaría al delegado de protección de datos.
6. **Evaluación de impacto:** el RGPD la exige antes de un tratamiento que probablemente entrañe alto riesgo para las
   personas (art. 35). Un control presupuestario de centros no lo alcanza; evaluar a los comerciales con datos
   detallados habría que mirarlo con el delegado.

## 5. Límites y puntos abiertos

- Este documento es orientación, no asesoramiento jurídico.
- La lista de la AEPD de tratamientos que requieren evaluación de impacto no se ha leído para este caso.
- Los artículos de la LOPDGDD sobre el deber de confidencialidad y el uso de dispositivos digitales solo se han leído
  resumidos.

## Fuentes

- Reglamento (UE) 2016/679, general de protección de datos (RGPD): arts. 4.1, 4.5 y 35 y considerando 26.
- Ley Orgánica 3/2018, de protección de datos personales y garantía de los derechos digitales (LOPDGDD).
- `../../data/raw/diccionario.md`: las columnas de cada tabla.

## Historial de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 27/11/2026 | primera versión |
| 1.1 | 27/11/2026 | revisado y aprobado por la dirección financiera: el texto libre de los apuntes; la desviación por cargo (D15); las tablas nuevas |
