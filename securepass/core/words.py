"""Vocabulario local propio. Cada palabra tiene el mismo peso."""

BASE = """agua aire ala alba arena arco árbol arte astro ave azul barco bosque brisa
campo canto casa cielo cine cima cobre coral costa cristal cubo disco eco faro flor
fuego gato gota hielo hoja isla lago lana libro lobo luz luna mar mesa miel monte
nave nube ola oro papel parque perla piedra pino playa puente río roca sal sol
tierra tren valle viento""".split()
END = """abril agosto alce arena barco café campo cedro cine cobre coco coral delta
enero espuma estrella faro fiesta flor fuente fresa gato hielo hoja isla jardín
junio lago lana lima lino lluvia luna madera mapa marzo mar miel molino monte
música nieve nube oro otoño pan pato pera pez piano pino plata playa queso rama
roca rosa seda sol tarde tigre torre trigo verano""".split()
MORE = """abeja abrigo acera aceite acero agua ajo alga alma amapola amigo ancla
ángel anillo antena araña arroz avión ballena banco bandera baño barro baya bebé
beso bicicleta bola bolsa botella brazo búho caballo cabeza cacao caja cama camino
camisa campana canal cara carta castillo cebolla cena centro cereza cero cesta
chico ciudad clase coche cocina color conejo copa corazón corona cosa cuento dedo
día diente dinero dragón dulce elefante enero equipo escuela espacio espejo espada
familia feliz figura finca fondo foto fruta gallo gente globo guitarra hermano
hora huevo idea invierno jabón juego lápiz leche león letra llave madre mano
manzana mañana miedo minuto mundo naranja noche ojo oveja padre palabra pato perro
pie puerta reloj rueda silla sueño taza tiempo vaso vela ventana vida zapato
queso radar remo ruta salto salsa santo sapo selva sombra sopa techo tela toro
tubo uva viaje vino voz zorro""".split()
WORDS = tuple(sorted(set(BASE + END + MORE)))
