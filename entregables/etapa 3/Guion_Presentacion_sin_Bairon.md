# Guion de la presentación de EcoConsumo (sin Bairon)

Versión para Andre y Joe, en caso de que Bairon no asista y la profesora pida presentar igual. Andre toma la
apertura de Bairon (diapositivas 1 a 4) y la enlaza con la justificación, sin cambio de turno.

Presentación en vivo del 03-12-2026 · duración permitida: **8 a 10 minutos** · objetivo: **9:30 a 9:45**.

| Tramo | Diapositivas | Expone | Tiempo | Acumulado |
|---|---|---|---|---|
| Apertura y justificación | 1 a 6 | Andre | 4:50 | 4:50 |
| Producto, matemática, GeoGebra y viabilidad | 7 a 10 | Joe | 4:30 | 9:20 |
| Cierre | 11 y 12 | Andre | 0:25 | 9:45 |

Ritmo de referencia: unas 130 palabras por minuto. Hablar pausado; no leer la diapositiva palabra por palabra.
El texto entre corchetes indica una acción y no se lee.

---

## Andre — diapositivas 1 a 6 (0:00–4:50)

### Diapositiva 1 · Portada (0:00–0:35)

> Buenas noches, profesora Nicole Godoy y compañeros. Somos el equipo de EcoConsumo, integrado por Bairon Tapia,
> quien hoy no pudo asistir, Joe Fernández y quien les habla, Andresaint Antoine. Presentamos el proyecto «EcoConsumo: análisis y
> optimización del consumo eléctrico residencial en Chile mediante modelación matemática», de la asignatura
> Funciones y Matrices, sección V-FB50-N2-P14-C1, de la carrera Analista Programador.
>
> En resumen, es una aplicación web que estima el consumo y el costo de cada artefacto del hogar, con el precio
> del kWh de su comuna, y permite simular cambios de hábitos.

### Diapositiva 2 · Contexto y problemática (0:35–1:25)

> En Chile, las tarifas eléctricas han subido: la Comisión Nacional de Energía proyectó un alza promedio de 4,9 %
> desde julio de 2026. Además, el precio del kWh varía según la región, la comuna y la compañía distribuidora: va
> desde $114,5 en Mejillones hasta $255 en Cañete, sin IVA.
>
> El problema es que la boleta informa solo el consumo total del mes, sin desglose por artefacto, por lo que las
> personas no saben cuáles generan mayor gasto. La consecuencia es que les cuesta reducir su consumo y pagan más.
>
> Como solución proponemos EcoConsumo: con la comuna del hogar asigna la compañía y el precio del kWh, estima el
> consumo y el costo de cada artefacto y permite simular cambios de hábitos.

### Diapositiva 3 · Objetivo y preguntas de investigación (1:25–2:05)

> Nuestro objetivo general es desarrollar un prototipo de aplicación web que permita calcular y optimizar el
> consumo eléctrico de un usuario cliente de la red eléctrica de Chile.
>
> Planteamos cuatro preguntas de investigación. Dos de matemática: qué datos de cada artefacto se necesitan para
> estimar su consumo, y qué gráficos comunican mejor el consumo y su evolución. Y dos de programación: cómo
> desplegar la aplicación en Vercel, y qué paradigma de programación conviene usar.

### Diapositiva 4 · Bitácora (2:05–2:40)

> Organizamos el trabajo con una bitácora, que se adjunta completa, en tres etapas: lanzamiento, uso de
> evidencias y producto. Registramos 50 tareas: 17 en clases y 33 en horas autónomas.
>
> Joe lideró el software y la matemática. Yo me encargué de las fuentes y la bibliografía. Bairon investigó las
> tarifas de 326 comunas y el catálogo de artefactos, y diseñó la parte visual de la presentación.

### Diapositiva 5 · Justificación del producto (2:40–3:25)

> Pasemos ahora a la justificación. ¿Por qué EcoConsumo? Porque los consumidores de la red eléctrica de Chile tienen un incentivo
> directo para usarla: en un contexto de alzas de tarifas, les permite reducir su gasto.
>
> Destacamos tres ventajas. Primero, al calcular el costo de cada artefacto, el usuario identifica fácilmente
> cuáles impactan más en su boleta. Segundo, el precio del kWh se asigna según su comuna y compañía distribuidora,
> por lo que la estimación refleja la tarifa de su zona; así respondemos a la variabilidad de precios que señalamos
> en la problemática. Tercero, el usuario recibe una retroalimentación clara, con gráficos y simulación de hábitos,
> que le permite aplicar técnicas de ahorro en su hogar.

### Diapositiva 6 · Respuestas con sus fuentes (3:25–4:50)

> A continuación respondemos las cuatro preguntas de investigación, cada una con su fuente.
>
> Pregunta 1: para estimar el consumo de un artefacto se necesitan su potencia en watts, la cantidad de unidades,
> las horas de uso al día, los días de uso al mes y la potencia en standby, es decir, lo que consume enchufado sin
> estar en uso. Con esos datos se modela la función de consumo. La fuente es el estudio de Fung y colaboradores,
> de 2003, sobre el consumo en standby de los artefactos del hogar.
>
> Pregunta 2: según Stephen Few, los gráficos de barras permiten comparar el
> consumo entre artefactos, y los gráficos de líneas, mostrar su evolución en el tiempo.
>
> Pregunta 3: el código en TypeScript y Svelte se almacena en GitHub; al conectar el repositorio con Vercel, la
> aplicación se publica automáticamente en internet con cada cambio, según la documentación de Vercel Academy.
>
> Pregunta 4: lo más adecuado es una combinación de paradigmas: objetos para representar los artefactos y funciones
> para procesar los datos y realizar los cálculos, según la documentación de TypeScript de Microsoft.
>
> Ahora, Joe les mostrará la aplicación funcionando.

---

## Joe — diapositivas 7 a 10 (4:50–9:20)

### Diapositiva 7 · Demostración en vivo (4:50–6:25)

Antes de empezar: dejar la aplicación abierta en una pestaña con la comuna sin elegir, y abrir una vez la pestaña
**GeoGebra** para que la calculadora quede cargada.

> Gracias, Andre. EcoConsumo es una aplicación web pública, sin inicio de sesión; pueden escanear el código QR
> para probarla. Haré una simulación en vivo.
>
> [Mi hogar → elegir la comuna Maipú] Primero ingreso la comuna, en este caso Maipú. La aplicación asigna
> automáticamente la compañía distribuidora, el precio del kWh y el cargo fijo; así incorporamos la observación de
> la profesora sobre la variabilidad de precios.
>
> [Cargar el hogar tipo «Familia de cuatro personas»] Luego cargo un hogar tipo: una familia de cuatro personas,
> con doce artefactos. [Cambiar las horas de uso de un artefacto] Si cambio las horas de uso, el consumo se
> recalcula en el acto: esa es la función de consumo.
>
> [Resultados] El hogar consume 192,6 kWh al mes, con una boleta estimada de $39.527, y el refrigerador aporta el
> 28 % del total. El gráfico de barras representa el vector de consumo; el de líneas, la sucesión del consumo mes a
> mes; y abajo está la matriz de artefactos por meses.
>
> [Simulación → «Desenchufar todo al no usar» y reducir las horas del televisor y del hervidor] Con estos cambios,
> el ahorro es de $6.367 al mes, es decir, $76.402 en doce meses.
>
> [Volver a la presentación, diapositiva 8] Ahora veamos la matemática que hay detrás de estos resultados.

**Plan B (sin conexión o si algo falla):** narrar lo mismo sobre las capturas de la diapositiva 7. No intentar
arreglar nada en vivo.

### Diapositiva 8 · Esquema de nociones matemáticas y GeoGebra (6:25–8:00)

> Este esquema resume cómo cada noción de la asignatura calcula un resultado.
>
> Uno, la función de consumo entrega el consumo de cada artefacto. Dos, esos
> resultados forman el vector de consumo E. Tres, su sumatoria da el total del hogar, 192,63 kWh. Cuatro, ese
> total entra en la función lineal de costo, C de E igual a p por E más F: $39.527. Cinco, el vector E por los días
> de cada mes forma la matriz de artefactos por meses. Y seis, la suma de cada columna es un término de la sucesión
> del consumo mensual, y el ahorro acumulado es una sucesión aritmética.
>
> [Cambiar a la aplicación → pestaña GeoGebra, vista «Función de costo»] La aplicación construye los mismos
> modelos en GeoGebra, la calculadora que usamos en clases, con los datos del hogar. Esta es la función de costo: la recta C de E, y el punto verde es el consumo de este hogar. GeoGebra
> calcula el mismo costo que la aplicación: coinciden.
>
> [Vista «Vectores y matriz»] Aquí GeoGebra recibe los vectores de potencia, horas y días, y calcula el vector E,
> la sumatoria y la matriz; el total vuelve a coincidir.
>
> [Volver a la presentación, diapositiva 9] En el código, estas nociones son funciones puras en un módulo propio,
> separado de la interfaz.

**Plan B:** si GeoGebra no carga, mostrar la captura «GeoGebra: C(E) coincide con la app» de la diapositiva 7.

### Diapositiva 9 · Conclusiones, reflexiones y viabilidad (8:00–8:55)

> En conclusión, el objetivo se cumplió: EcoConsumo calcula y permite optimizar el consumo artefacto por artefacto,
> con la tarifa de la comuna, y está publicada en Vercel con base de datos en Supabase.
>
> Como reflexión, las nociones matemáticas dejaron de ser ejercicios aislados: cada una responde una pregunta
> concreta del hogar.
>
> También evaluamos, como planteó la profesora, si EcoConsumo es económicamente viable como producto para vender,
> por ejemplo, a una empresa eléctrica o a una entidad del Estado. Nuestra conclusión es que, por ahora, no:
> aunque es una herramienta útil, es difícil monetizarla, y habría que mejorar su interfaz de usuario. En el caso
> del Estado, las licitaciones públicas para este tipo de herramientas o estudios son muy exigentes con el
> historial y la experiencia de los equipos; como somos estudiantes, esa vía no sería posible.
>
> Como proyección, queremos actualizar las tarifas y conectar medidores inteligentes para medir en lugar de
> estimar.

### Diapositiva 10 · Mapa de impacto TFL (8:55–9:20)

> Finalmente, el mapa de impacto. Funciones y Matrices se apoya en Álgebra e impacta en la carrera: las
> funciones puras, en Programación Orientada a Objeto; los vectores, matrices y sumatorias, en Bases de Datos; los
> gráficos, en Front End; y el desarrollo completo de una aplicación, en Proyecto Integrado.
>
> Andre cierra con la bibliografía.

---

## Andre — diapositivas 11 y 12 (9:20–9:45)

> Gracias, Joe. Por último, la bibliografía, en formato APA 7 y en orden alfabético. Incluye artículos
> científicos, noticias sobre el alza de tarifas, datos de tarifas por comuna, material del curso y documentación
> oficial de las herramientas utilizadas. [Pasar a la diapositiva 12]
>
> Con esto finalizamos nuestra presentación. Muchas gracias por su atención; quedamos atentos a sus preguntas.

---

## Control del tiempo

- **Si van atrasados** (Joe empieza después de las 5:00): en la diapositiva 8 mostrar solo la vista «Función de
  costo» de GeoGebra; en la 9, omitir la proyección (nunca la viabilidad, que pidió la profesora); en la 10, decir
  solo la primera oración y «Andre cierra con la bibliografía».
- **Si van adelantados** (Joe empieza antes de las 4:20): en GeoGebra, mostrar también la vista «Sucesión» (por
  mes y acumulado).
- No bajar de 8:00: si al terminar la diapositiva 10 el reloj marca menos de 7:30, Joe explica también las
  competencias desarrolladas (modelar un problema real con funciones, verificar resultados con GeoGebra y pruebas
  unitarias, y trabajo colaborativo).

## Posibles preguntas de la profesora

| Pregunta | Responde | Idea clave |
|---|---|---|
| ¿De dónde salen las tarifas? | Joe | Investigación de Bairon: 522 registros en 326 comunas (TarifasChile, Mapache.ai), cargados en la app. |
| ¿Cómo se organizaron? | Andre | Bitácora de 50 tareas: 17 en clases y 33 en horas autónomas. |
| ¿Por qué se suma el standby? | Andre | El artefacto consume mientras está enchufado sin usarse: S · (24 − h) horas (Fung et al., 2003). |
| ¿Qué es la matriz M? | Joe | Filas = artefactos, columnas = meses; Mᵢⱼ = Eᵢ · Dⱼ / 30, con los días reales de cada mes. |
| ¿Por qué el ahorro es una sucesión aritmética? | Joe | El ahorro mensual r es constante, así que Aₙ = n · r. |
| ¿Cómo se publica la app? | Andre | GitHub conectado a Vercel: cada cambio se despliega automáticamente. |
| ¿Qué faltaría para venderla? | Joe | Una forma de monetizarla, una interfaz más pulida y un equipo con historial comprobable para postular a licitaciones. |
