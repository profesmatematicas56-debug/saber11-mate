# App "Saber 11 · Inglés" (PWA)

App web instalable para que los estudiantes de grado 11 practiquen la prueba de Inglés del Saber 11 en el celular. Funciona en Android y iPhone, sin internet después de abrirla una vez.

## Qué tiene (etapa 1)

- **Práctica rápida:** 11 preguntas cortas (partes 1 a 3) con la explicación al responder.
- **Simulacro completo:** las 7 partes en el orden del examen, 55 preguntas. Se pueden cambiar respuestas; califica al final por parte y por nivel MCER, con un nivel estimado orientativo.
- **Por parte:** cada una de las 7 partes por separado.
- **Mis errores**, **Mi progreso** (racha, aciertos por parte y por nivel A1/A2/B1).

## La prueba real (fuentes ICFES)

- 55 preguntas en la segunda sesión (guía de orientación Saber 11, 2026-2).
- 7 partes, con estos pesos: 1 vocabulario 11 %, 2 avisos 11 %, 3 conversaciones 11 %, 4 gramática en texto 18 %, 5 lectura literal 16 %, 6 lectura inferencial 11 %, 7 léxico y gramática en texto 22 %.
- El ICFES publica los pesos, no el número exacto de preguntas por parte. El simulacro usa 5, 7, 6, 10, 9, 6 y 12, que es un reparto propio según esos pesos.
- Niveles de desempeño del ICFES: Pre A1, A1, A2 y B1. La prueba no evalúa escucha, habla ni escritura.

## De dónde salen las preguntas

Están escritas a mano en `generador/icfes_ingles/contenido/parte1.txt` … `parte7.txt`, en texto plano, para que el docente pueda corregirlas sin programar (el formato está al inicio de cada archivo). Son originales: no son preguntas del ICFES.

Antes de publicar, `python -m icfes_ingles.auditoria` revisa:

- que cada pregunta tenga una sola respuesta marcada, el número de opciones de su parte y explicación;
- que no haya opciones repetidas;
- en la parte 1, que la palabra no aparezca en su propia descripción;
- en las partes 5 y 6, que lo que la explicación cita entre comillas sí esté en el texto;
- que cada texto tenga las preguntas que pide el simulacro;
- avisos: si la opción correcta es la más larga demasiadas veces (pista involuntaria) y palabras raras según un corrector ortográfico.

Lo que el programa **no** puede revisar: que los distractores sean de verdad incorrectos. Eso lo revisa el docente con el documento de auditoría.

## Resultados al docente (opcional, gratis)

Igual que en la app de matemáticas: hoja de Google + `fuente/apps_script_resultados.gs` + URL en `fuente/config.js`. Solo envían resultados los estudiantes que marcan la casilla en "Mis datos" (datos de menores, Ley 1581 de 2012: hágalo con autorización del colegio o del acudiente).

## Armar y publicar

Esta app vive en la carpeta `ingles/` del repositorio de la app de matemáticas y se publica junto con ella en `/ingles/`.

`python construir_app.py --salida publicar` arma la carpeta. En GitHub, `.github/workflows/publicar.yml` audita y publica en GitHub Pages en cada cambio.

## Limitaciones

- El banco es fijo (317 preguntas, alcanza para 5 simulacros distintos). A diferencia del de matemáticas, el contenido no se genera al azar: crece cuando se escriben textos nuevos.
- Cada pregunta trae una explicación de la respuesta correcta, no una por cada opción incorrecta.
- El nivel estimado y el porcentaje no equivalen al resultado del ICFES.
- El progreso vive en el navegador del celular.

## Ruta MCER tipo Duolingo (etapa 2, A1.1 a C1.2)

- 10 subniveles (A1.1 a C1.2; el ICFES mide hasta B1), 40 lecciones, 323 oraciones, en `generador/icfes_ingles/ruta/*.txt` (formato al inicio de `A1_1.txt`).
- Cada lección arma 12 ejercicios al azar: emparejar palabras, ordenar palabras (español → inglés), ¿qué significa?, escuchar y elegir, dictado y gramática. Lo fallado vuelve al final.
- XP, meta diaria de 30 XP y racha. Las lecciones se abren en orden; la prueba de cada subnivel (15 ejercicios, 80 %) abre el siguiente y sirve para saltarse un nivel.
- La voz es la del celular (speechSynthesis): gratis y sin enviar nada. Si no hay voz en inglés, escuchar y dictado se cambian por lectura.
- El dictado acepta contracciones (I'm = I am) y avisa si hay un error pequeño de ortografía.
- `python -m icfes_ingles.ruta` audita la ruta (mínimos por lección, traducciones o vocabulario repetidos que vuelvan ambiguo un ejercicio, oraciones muy largas, ortografía).

## Hablar y escribir (etapa 3)

- Tareas por subnivel en `generador/icfes_ingles/produccion/tareas.txt`: 4 preguntas orales y 2 escritos por subnivel (40 y 20 en total). La auditoría (`python -m icfes_ingles.produccion`) exige que la respuesta modelo de cada tarea pase las mismas reglas con que se califica al estudiante.
- **Repetir frases:** la app dice la frase (voz del celular), el estudiante la repite y el reconocimiento de voz del navegador la pasa a texto. Se marca qué palabras se entendieron. No califica la pronunciación fonema por fonema.
- **Responder preguntas:** se revisa la extensión, que use la estructura del nivel (por ejemplo, pasado simple) y que no meta español.
- **Escribir:** rúbrica automática de 100 puntos: extensión 25, estructuras del nivel 25, forma 15 y gramática y ortografía 35 (LanguageTool, gratis; si no hay internet, se califica sin esa parte).
- **Practicar con IA:** la app arma un ejercicio para pegar en el chatbot propio del estudiante. La app no se conecta a ninguna IA.
- **Exámenes oral y escrito:** se envían a la hoja del docente (si el estudiante lo autorizó) con lo que la app entendió o el texto escrito en la columna "detalle".
- Privacidad: el reconocimiento de voz de Chrome usa los servidores de Google y LanguageTool recibe el texto escrito. La app no graba audio.
- Requisitos: Chrome en Android para hablar. En iPhone, el reconocimiento depende de la versión de Safari.
