# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué
cuesta. El README las resume; aquí está el detalle. Un identificador
D-NN no se reutiliza: si una decisión cambia, se marca como reemplazada
y se crea otra.

## D-01 Recuperación por palabras clave, sin embeddings

- **Estado:** vigente
- **Contexto:** El corpus de la Chocolatería tiene diez documentos
  cortos (doc1 a doc10) y el servicio debe dar resultados repetibles,
  sin red ni claves, para poder probarlo.
- **Decisión:** Se recuperan hasta tres documentos cuyas palabras
  clave, comparadas sin tildes ni mayúsculas, aparecen en la pregunta
  (servicio/cadena.py).
- **Alternativas descartadas:** Búsqueda por embeddings: exige un
  modelo y una red que las pruebas no deben necesitar, y con diez
  documentos no aporta. Búsqueda de texto completo: sigue sin entender
  el sentido y agrega una dependencia.
- **Costo:** No distingue el sentido ni reconoce sinónimos ni otros
  idiomas, y el corpus simulado no trae las reseñas de clientes del RAG
  completo. Lo declaran LIM-01, LIM-02 y LIM-07.

## D-02 Modelo simulado por omisión, y falla a la vista

- **Estado:** reemplazada
- **Contexto:** Las pruebas y las demostraciones no pueden depender de
  un servicio externo, y un modelo caído no debe contestar con otro
  sin avisar. En el Gate 3 la reemplaza D-08: el cliente de Gemini se
  integró, el modelo real pasa a ser el de la entrega y el respaldo se
  retiró. La regla de fallar a la vista se conserva.
- **Decisión:** MODELO vale simulado por omisión. Con MODELO=real y sin
  modelo disponible, el servicio responde 503. El respaldo solo actúa
  si PERMITIR_RESPALDO=1, y /salud dice cuál atiende.
- **Alternativas descartadas:** Caer siempre al simulado: oculta
  fallos y entrega respuestas que nadie pidió. Exigir siempre el modelo
  real: impide ejecutar el proyecto sin clave.
- **Costo:** Quien pide el modelo real y no lo tiene recibe un error en
  vez de una respuesta, las respuestas del simulado son frases
  literales de los documentos y el cliente de Gemini aún no está
  integrado (docs/respaldos.md).

## D-03 Un contrato en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La entrada del cliente no es de fiar y los componentes
  de la cadena deben fallar de forma que se pueda diagnosticar.
- **Decisión:** pydantic valida la pregunta (3 a 500 caracteres) y el
  número de pedido (CH-0000); cada componente valida lo que recibe y
  lo que devuelve; todos los errores tienen codigo, mensaje y campos,
  y no repiten lo que envió el cliente.
- **Alternativas descartadas:** Validar solo en la ruta: un componente
  defectuoso pasaría datos malos al siguiente. Mensajes de error
  libres: cada ruta fallaría distinto y los clientes no podrían
  depender de ellos.
- **Costo:** Más código en cada componente, y mensajes de pydantic en
  inglés, como se ve en los ejemplos E-04 y E-07 de docs/api.md.

## D-04 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Un filtro único se evade, y una instrucción en el
  prompt no obliga al modelo.
- **Decisión:** Un filtro revisa la pregunta, otro los documentos
  recuperados y otro la salida; además se descarta la respuesta que no
  se apoya en los documentos. Los registros guardan longitudes y
  conteos, nunca el texto de la pregunta.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el
  modelo puede ignorarlas. Solo un filtro de entrada: una orden
  escondida en un documento lo atraviesa.
- **Costo:** Las reglas leen palabras y no ven una orden disfrazada ni
  una afirmación sutil. Lo declaran LIM-03, LIM-04 y LIM-05, con
  revisión manual semanal.

## D-05 Dos contenedores: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz es una pieza de demostración y no debe
  poder tocar el modelo ni la clave.
- **Decisión:** api e interfaz son dos servicios de compose.yaml. La
  interfaz solo llama a la API por la red interna.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz
  heredaría el acceso a la clave. Una página estática servida por la
  API: no ejercita la red entre servicios.
- **Costo:** Dos imágenes que mantener, y un arranque que debe esperar
  a que la API esté sana.

## D-06 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que
  nadie lo note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el
  servicio, y python generar_api_md.py --comprobar avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo /docs de
  FastAPI: no explica los casos, los errores ni los pedidos de ejemplo.
- **Costo:** Cada operación nueva exige al menos un ejemplo, y lo que
  no sale del contrato, como los campos de /salud, se escribe a mano en
  ejemplos_api.py.

## D-07 Alérgenos sin la aprobación humana del RAG completo

- **Estado:** vigente
- **Contexto:** La ficha exige que una persona apruebe cada respuesta
  sobre alérgenos (RF-05, CA-06). Esa aprobación existe en el RAG
  completo del Bloque 32, hecho con LangGraph, y no en este servicio.
- **Decisión:** Este servicio responde de inmediato y no se publica a
  clientes. Mientras no se integre RF-05, una persona aprueba cada
  respuesta de alérgenos antes de enviarla (riesgo R-10).
- **Alternativas descartadas:** Integrar ahora el grafo de LangGraph:
  agrega dependencias y estado que este servicio no tiene. Negarse a
  responder sobre alérgenos: deja sin servicio la pregunta más
  delicada en vez de controlarla.
- **Costo:** El escenario MP-06 falla y el servicio no puede usarse con
  clientes sin una persona al lado. Lo declara LIM-06.

## D-08 Gemini es el modelo de la entrega, y falla a la vista

- **Estado:** vigente
- **Contexto:** El Gate 3 pide la solución con el modelo real. El
  cliente de Gemini (google-genai) quedó integrado y probado, así que
  se cumplió la condición de retiro del respaldo (docs/respaldos.md).
  Reemplaza a D-02.
- **Decisión:** MODELO vale real por omisión y usa GEMINI_MODELO
  (gemini-3.5-flash-lite). Sin clave, sin cuota, sin red o tras 15 s de
  espera, el servicio responde 503 modelo_no_disponible y /salud dice
  el motivo. El respaldo y PERMITIR_RESPALDO se retiraron. Las pruebas
  automáticas fuerzan el modelo simulado (tests/conftest.py) y las que
  llaman a Gemini se omiten sin GEMINI_API_KEY.
- **Alternativas descartadas:** Mantener el respaldo para cuando se
  agote la cuota: contestaría con frases literales sin que el cliente
  lo pida. Caer en silencio al simulado: oculta la caída de Gemini.
  Usar LangChain (langchain-google-genai): agrega dependencias que el
  servicio no necesita para una sola llamada.
- **Costo:** Cada consulta al modelo real cuesta, tarda y depende de la
  cuota, la red y la clave de Google; sin ellas el cliente recibe un
  error y no una respuesta. Las respuestas de Gemini no son idénticas
  de una vez a otra. Lo declara LIM-08 (riesgo R-11).

## D-09 El modelo se elige en cada consulta

- **Estado:** vigente
- **Contexto:** La interfaz y la demostración deben poder comparar
  Gemini con el modelo simulado sin reiniciar el servicio, y quien usa
  la API debe saber qué modelo contestó.
- **Decisión:** POST /consulta acepta el campo opcional modelo (real o
  simulado; otro valor responde 422 sin repetir lo enviado). Si no
  viene, manda la variable MODELO. La respuesta trae el campo modelo
  con el que contestó, y la interfaz ofrece una lista desplegable.
- **Alternativas descartadas:** Solo la variable MODELO: obliga a
  reiniciar el contenedor para comparar. Dos rutas distintas, una por
  modelo: duplica el contrato y la documentación.
- **Costo:** Un campo más que validar y documentar, y cualquier cliente
  puede elegir el modelo real y gastar cuota; no hay un límite de
  consultas por cliente.

## D-10 Saludos y preguntas sin contexto no llaman al modelo

- **Estado:** vigente
- **Contexto:** Con el modelo real cada llamada cuesta. Un saludo no
  necesita al modelo, y una pregunta sin documentos recuperados solo
  puede contestarse con "No tengo información suficiente".
- **Decisión:** Un saludo ("Hola", "Buenas tardes") se responde con un
  texto fijo que dice de qué temas puede ayudar. Sin documentos
  recuperados, el modelo real devuelve la respuesta de "no sé" sin
  llamar a Gemini. Si Gemini dice que no sabe, no se listan fuentes.
- **Alternativas descartadas:** Mandar todo a Gemini: gasta cuota en
  saludos y en preguntas que el corpus no cubre, y abre la puerta a
  que invente. Detectar saludos con el modelo: cuesta una llamada para
  algo que una lista de palabras resuelve.
- **Costo:** Un saludo con otras palabras ("hola, necesito ayuda") no se
  reconoce como saludo y pasa por la recuperación, y la lista de
  palabras de saludo se mantiene a mano en servicio/cadena.py.
