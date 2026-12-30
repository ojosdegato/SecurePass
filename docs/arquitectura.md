# Arquitectura y modelo de generación

El lanzador inicializa Qt y la traducción de Qt según el idioma guardado. La ventana toma una instantánea de las opciones en un objeto inmutable. Worker genera el lote en un QThread y entrega la lista por una señal al hilo gráfico. La cancelación y el cierre solicitan la interrupción entre elementos. Si hay una entrega pendiente, la ventana descarta el lote cancelado. Los servicios aíslan QSettings, el portapapeles y la creación exclusiva de archivos.

El núcleo no importa Qt. Para un alfabeto deduplicado de N símbolos y longitud L hay N elevado a L cadenas equiprobables. Sin repeticiones consecutivas hay N por (N−1) elevado a L−1. En cada posición posterior se elige uniformemente entre las N−1 alternativas. Para exigir categorías se aplica inclusión-exclusión sobre los alfabetos restantes al retirar cada combinación de grupos. Esto admite categorías solapadas.

Se descartan cadenas que incumplen las exigencias o contienen triples ascendentes o descendentes del alfabeto, dígitos o filas QWERTY. Tras 512 intentos por resultado se informa de un fallo, incluso si existía una solución poco probable. La selección por rechazo conserva la uniformidad entre los resultados aceptados. La entropía se calcula como logaritmo en base dos del recuento. Cuando se usa rechazo para filtrar triples, el recuento previo es una cota superior.

Con hasta diez caracteres posibles, el filtro de secuencias emplea programación dinámica. Para cada pareja final y número de posiciones pendientes se suman los recuentos de las continuaciones válidas. Un índice uniforme entre cero y el total menos uno selecciona la cadena recorriendo esos intervalos. El recuento por inclusión-exclusión usa estas mismas tablas para descontar las cadenas que omiten categorías obligatorias. La selección descarta los resultados que omiten alguna de ellas. Así se calcula la entropía exacta y se evita rechazar cadenas largas por contener triples prohibidos. El límite de diez acota el tamaño de las tablas. Cada lote reutiliza los recuentos y genera índices independientes.

Las frases usan palabras únicas separadas por caracteres no alfabéticos. La entropía suma el logaritmo en base dos del tamaño del vocabulario por palabra y el de cada sufijo aleatorio. Los PIN usan diez símbolos. Estas medidas describen el proceso de generación. La puntuación del analizador manual tiene otra escala y depende de patrones conocidos.

La prueba de frecuencias busca desviaciones evidentes en una muestra. No certifica el generador ni la fuente de aleatoriedad.
