# App "Saber 11 · Matemáticas" (PWA)

App web instalable para que los estudiantes de grado 11 practiquen Matemáticas en el celular. Funciona en Android y iPhone, sin internet después de abrirla una vez, y se actualiza sola.

## Qué tiene

- **Practicar:** el estudiante escoge 10, 15 o 20 preguntas (máximo 20). Se reparten como en el examen: Interpretación 34 %, Formulación 43 %, Argumentación 23 %.
- **Tiempo:** 2,5 minutos por pregunta (25, 37,5 o 50 minutos). El reloj corre aunque cierre la app; si se acaba, la práctica se califica sola.
- **Respuestas solo al final:** puede cambiar sus respuestas mientras haya tiempo. Al terminar ve el puntaje por competencia y componente, y en cada pregunta la respuesta correcta con su procedimiento y el error de la opción que marcó.
- **Nunca repite una pregunta que ya vio.** Cuando se acaban las de la semana, la app se lo dice; cada lunes llegan nuevas.
- **Por tema:** Estadística, Álgebra y cálculo, Geometría, por competencia o por cada uno de los 108 temas.
- **Oficiales ICFES:** las 67 preguntas publicadas (2018/2019 y 2026), con las mismas reglas. Son fijas: cuando las responde todas, no hay más.
- **Mi progreso:** racha de días, aciertos por competencia y componente, temas más débiles.
- Figuras a color. Diseño en modo noche con degradados, niveles, XP, insignias y confeti.
- Las 67 oficiales traen procedimiento escrito y verificado contra la clave del ICFES.

## De dónde salen las preguntas

La app no tiene preguntas escritas a mano. El script `construir_app.py` llama al generador auditado (`icfes_mate.exportar_app`), que usa las mismas plantillas, el mismo auditor y las mismas figuras que los cuadernillos PDF. Cada pregunta pasa la revisión general y el cálculo independiente; si alguna falla, se descarta. Hoy: 1.269 preguntas de 108 plantillas (12 por plantilla, repartidas entre sus situaciones; algunas tienen menos combinaciones posibles).

## Se actualiza sola

El repositorio trae una tarea de GitHub Actions (`.github/workflows/publicar.yml`), gratis en repositorios públicos:

- **Cada lunes a las 5:00 a. m.** corre la auditoría completa, genera unas 1.250 preguntas nuevas con una semilla distinta por semana y publica la app. Nadie tiene que hacer nada.
- **Cada vez que cambia el código** (por ejemplo, plantillas nuevas del generador) vuelve a publicar.
- Si la auditoría encuentra un error, no publica y queda en línea la versión anterior. GitHub le manda un correo al dueño.
- Los celulares bajan la versión nueva la próxima vez que abran la app con internet.
- En cada sesión salen primero las preguntas que el estudiante nunca ha visto; luego las que falló.

Lo que no es automático: meter al repositorio una versión nueva del generador (plantillas nuevas). Eso lo sube Claude.

Para armarla a mano: `python construir_app.py --generador generador --oficial banco_oficial --salida publicar`

## Resultados al docente (opcional, gratis)

1. Crear una hoja de Google → Extensiones → Apps Script → pegar `apps_script_resultados.gs`.
2. Implementar → Nueva implementación → Aplicación web. Ejecutar como: Yo. Acceso: Cualquier persona. Copiar la URL `/exec`.
3. Pegar la URL en `config.js` → `hojaURL` y volver a publicar.

Cada práctica terminada llega como una fila: fecha, nombre, curso, tipo, puntaje, aciertos por competencia y componente, temas fallados y minutos. Si el estudiante no tiene internet, el resultado se guarda y se envía cuando vuelva la señal.

## Limitaciones (para saberlas de antemano)

- El progreso vive en el navegador del celular. Si el estudiante borra los datos de Chrome/Safari, lo pierde. En iPhone, si no la instala en la pantalla de inicio, Safari puede borrar los datos tras unas semanas sin abrirla.
- El nombre lo escribe el estudiante: no hay contraseña, así que alguien podría escribir el nombre de otro.
- Las claves están en el archivo de preguntas. Un estudiante que sepa abrir el código del navegador las puede ver. Para practicar no importa; para una nota, use el cuadernillo PDF en clase.
- El porcentaje no equivale al puntaje oficial del ICFES (que usa otro modelo estadístico).
