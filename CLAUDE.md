# La Hora Muerta: cómo producir episodios

Canal de terror narrado y animado de Giuseppe (@relatoslahoramuerta en Instagram, TikTok y YouTube).
Cada episodio es un video vertical 1080×1920 de 55-75 s: narración de "Lázaro" (ElevenLabs), escenas animadas con
Python (siluetas, niebla, brillos, partículas), subtítulos tipo karaoke y ambientación sonora sintetizada.
Se publica vía Metricool como **BORRADOR**: Giuseppe lo revisa y lo programa él. Nunca publiques directo.

## Estructura
- `motor/engine.py`: motor de render común (helpers, subtítulos, encabezado). `python3 motor/engine.py <ep> stills|video [i...]`
- `motor/split_voice.py`: corta `voz.mp3` en una pista por frase (`pv00.wav`…) y escribe `vmeta.json`.
- `motor/build.sh <ep> <nombre>`: render + audio + video final en `videos/<nombre>.mp4` (~30 MB).
- `episodios/<ep>/`: `lines.json` (frases + toma), `shots.py` (una función por toma), `meta.json` (encabezado, pausas), `audio.py` (ambiente).
  Usa `ep02-casa-matusita` como plantilla: es el más limpio.
- `historias.json`: publicadas e ideas pendientes. No repitas historias.
- `videos/`: los mp4 finales. Metricool los toma de
  `https://raw.githubusercontent.com/giuseppehm20-cloud/la-hora-muerta/main/videos/<nombre>.mp4`

## Proceso de cada episodio
1. **Historia:** toma la siguiente idea de `historias.json` (en orden) o crea una mejor. Si la idea ya tiene carpeta en
   `episodios/` con `lines.json`, usa ese guion (revísalo, puedes pulirlo). Reglas:
   - Desde dic 2026 el canal hace **relatos de suspenso con giro**, no leyendas contadas como ficha, con personajes
     inventados. Las leyendas latinoamericanas (andinas, amazónicas, urbanas) sirven de base, pero siempre con trama,
     pistas y giro. Sobre lugares reales usa "dicen", "cuentan". Nada sobre personas privadas reales.
   - **Público internacional (toda Latinoamérica y España):** español neutro, que se entienda en cualquier país.
     - Nada de jerga ni palabras solo peruanas: "bus" o "autobús" (no "combi"), "pasaje" (no "cobrador"), "plata" → "dinero",
       "chamba" → "trabajo", "jato" → "casa". Si dudas de que un mexicano o un argentino lo entienda, cámbialo.
     - Lugares genéricos: "una ciudad", "la capital", "un pueblo en las montañas", "la selva", "un río". Nada de nombres de
       distritos, calles, ríos ni monedas locales (no Breña, Rímac, Huancayo, inti, sol). Los relatos pasan en un
       "cualquier lugar de Latinoamérica" que el espectador pueda sentir como suyo.
     - Las criaturas de leyenda pueden conservar su nombre (Tunche, Chullachaqui, Muqui), pero se presentan en media frase
       para quien no las conoce ("en la selva le dicen el Tunche").
     - La esencia (sierra, selva, buses de noche, casas viejas, cementerios) se mantiene en las animaciones y los sonidos.
   - Sin gore ni sangre explícita (YouTube no monetiza contenido "perturbador"): miedo por tensión, sonido y lo que no se ve.
   - **La fórmula (lo que pidió Giuseppe: que atrape, que dé miedo saber qué pasará y que al final "todo se conecta"):**
     a. **Gancho en plena acción** con una contradicción: algo que no debería pasar ("A las 3:07 sonó el intercomunicador
        del 7. Ese departamento está vacío desde 2009."). Nada de presentaciones.
     b. **2-3 pistas sembradas** en la primera mitad, dichas de pasada (una moneda vieja, un número, un sonido, alguien que
        no habla). El espectador las ve pero no sabe que importan. Cada pista se **muestra en la animación** (objeto visible
        en la toma) y si puede, tiene su **sonido propio**.
     c. **Escalada:** cada frase sube la tensión; frases cortas en el tramo final. Una pregunta implícita sin responder
        ("¿quién toca?") que mantenga al espectador hasta el final.
     d. **El giro** en el último 20 %: una revelación que cambia el sentido de las pistas. Justo después, una toma
        **flashback** de 2-3 s que repasa las pistas en cortes rápidos (rojo/desaturado, sonido de rebobinado y el sonido
        de cada pista) mientras Lázaro las nombra ("La moneda. El silencio. La noticia."). Ese es el momento "uy, todo se conecta".
     e. **Final abierto:** después del giro, una última amenaza que deja incertidumbre (que va a volver a pasar, que le
        toca a alguien más, que ahora viene por quien escucha). Nunca cierres del todo ni expliques el monstruo.
     f. Última frase = pregunta para comentarios ligada al giro.
   - **Universo conectado:** cada episodio esconde un detalle de otro anterior (la hora 3:07, la ruta 73, una moneda
     de inti, el silbido del Tunche, el casco del Muqui). Un objeto en el fondo de una toma, no se nombra. Anota en
     `historias.json` (`"guiño"`) qué escondiste para que el siguiente lo retome.
   - **Historias en 2 partes** (cuando la idea lo marca con `"partes": 2`): la parte 1 termina en el peor momento
     ("…y la puerta empezó a abrirse." + "Parte 2 el viernes"), la parte 2 empieza con un resumen de 1 frase. Martes = parte 1,
     viernes = parte 2. En el texto de Metricool pon "Parte 1/2".
2. **Guion** (`lines.json`): 15-19 frases, 700-950 caracteres en total. Frase 1 = gancho. Última = pregunta para comentarios.
   Cada frase lleva `"shot"` con un nombre de toma. Puede llevar `"speed"` (no se usa con ElevenLabs).
   Antes de seguir, relee el guion como espectador: ¿la frase 1 obliga a quedarse? ¿las pistas están antes del giro?
   ¿el giro cambia el sentido de algo ya dicho? ¿queda una duda al final? Si alguna respuesta es no, reescribe.
3. **Créditos:** `account_get_usage` de ElevenLabs. Si lo que queda no alcanza para el guion (+500 de margen), NO generes: avisa a Giuseppe y para.
4. **Voz:** `creative_generate_speech` con `voice_id=3amlBWhQrrewyPfd6zPh` (Lázaro), `model_id=eleven_v4`, `generations_count=1`.
   Texto = frases unidas por saltos de línea; puedes usar etiquetas como `[low, slow, ominous]`, `[whispering]`, `[tense]`, `[quietly]`, `[normal tone]`.
   Luego `creative_get_generations` → descarga `preview_url` con `curl -o episodios/<ep>/voz.mp3`.
5. **Cortar voz:** usa los tiempos por palabra que devuelve `creative_get_flow_run_status` (campo `words`): para cada frase,
   inicio de su primera palabra y fin de la última (ignora las etiquetas entre corchetes), y corre
   `python3 motor/cut_words.py episodios/<ep> '[[ini,fin],[ini,fin],...]'`. Es más exacto que `split_voice.py`
   (que detecta silencios y puede desalinear frases; úsalo solo si no hay `words`). Revisa que cada tramo calce con su frase.
6. **Escenas:** escribe `shots.py` con una función `sh_<toma>(t, d_)` por toma que devuelva la imagen float (H×W×3), y al final
   `SHOTS`, `NOCAP` (tomas sin subtítulo, p. ej. títulos grandes) y `CAPY` (altura del subtítulo por toma; por defecto 640).
   Escribe `meta.json` (`header`: "LA  HORA  MUERTA   ·   <SERIE>", `pads`: pausa tras cada frase, 0.15-1.9 s; más larga tras golpes).
   Escribe `audio.py` copiando el de ep02 y ajustando efectos a las tomas (ST[i] = inicio de la frase i).
   Para la toma flashback, una función que llame a las `sh_` de las tomas con pistas y alterne cada ~0.25 s, con tinte
   rojo o desaturado y un destello en cada corte. En el audio: rebobinado (barrido descendente rápido) + el sonido de cada pista.
   Silencio casi total justo antes del giro: el silencio asusta más que el ruido.
7. **Revisión:** `python3 motor/engine.py episodios/<ep> stills` y MIRA `sheet.jpg`: texto que tape la acción, siluetas invisibles,
   subtítulos cortados. Corrige antes del render.
8. **Render:** `bash motor/build.sh episodios/<ep> <ep>` (5-8 min). Revisa 4-6 fotogramas del video final.
9. **Subir:** `git add -A && git commit -m "<ep>" && git -c push.negotiate=true push`. Comprueba con `curl -sI` que la URL raw responde 200.
10. **Metricool:** `createScheduledPost` en blogId `8756969`, `draft: true`, fecha a las 20:00 America/Lima del día que toca, con:
    - `media`: [URL raw], `providers`: instagram, tiktok, youtube
    - `instagramData`: `{"type":"REEL","showReelOnFeed":true,"isAiGenerated":true}`
    - `tiktokData`: `{"privacyOption":"PUBLIC_TO_EVERYONE","isAigc":true,"title":"<gancho corto>"}`
    - `youtubeData`: `{"title":"<gancho> | <título>","type":"short","privacy":"public","madeForKids":false,"isAiGeneratedContent":true,"category":"FILM_ANIMATION","tags":[...]}`
    - `text`: 3 líneas (gancho, contexto, pregunta 👇) + 6-8 hashtags generales, no de un país
      (#terror #historiasdeterror #relatosdeterror #suspenso #miedo #creepypasta #lahoramuerta …; solo agrega #leyendas o el
      nombre de la criatura si el episodio la tiene)
    - Portada: añade `videoCoverMilliseconds` con el momento del título grande del episodio (la toma con texto en NOCAP o la
      frase más impactante). Si Metricool responde `VIDEO_THUMBNAIL_NOT_APPLICABLE` (canal de YouTube sin verificar), repite
      la llamada sin ese campo, una sola vez. YouTube: @relatos.lahoramuerta.
11. **Registro:** agrega el episodio a `historias.json` (estado "borrador") y quítalo de ideas; commit y push.
12. **Aviso:** resume a Giuseppe en 3-4 líneas: títulos, fechas de los borradores, créditos que quedan, enlace al planificador.
13. **Alertas de plan** (añádelas al aviso solo cuando apliquen):
    - **ElevenLabs:** si tras generar quedan menos de ~1.800 créditos (no alcanza para los 2 episodios del domingo siguiente) y la
      renovación es en más de 7 días, recomiéndale el plan **Starter** (30 mil créditos, $6/mes; a veces el primer mes cuesta $1;
      https://elevenlabs.io/app/subscription). Si la renovación está cerca, dile solo que esa semana sale un episodio.
    - **Metricool:** el plan gratis permite 20 publicaciones por mes natural. Cuenta en `historias.json` los episodios con fecha de
      este mes; si con los nuevos borradores se pasa de 18, avísale que el resto del mes no saldrá todo y que el **Starter**
      (publicaciones ilimitadas, unos $20-25/mes) lo resuelve. Recomiéndalo solo si las métricas del canal van creciendo.
    - Nunca pagues ni cambies planes tú: solo avisa.
