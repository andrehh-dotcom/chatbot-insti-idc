# 10 · Flujos del MVP y usuarios de prueba

> Este documento describe el recorrido completo de cada opción del menú y los datos para probarlo.
> El objetivo es que un **usuario común** pueda usar el bot sin callejones sin salida: siempre hay
> una opción para volver o para hablar con una persona.

## Menú principal

```
¡Hola! Soy el asistente virtual del IDC. ¿En qué te ayudo?

1. Postulante
2. Estudiante
3. Egresado
4. Información general
5. Hablar con una persona
```

Desde cualquier punto: `0` o `menú` vuelve al menú principal.

## Mapa de estados

```
inicio
  └─ menu
       ├─ 1 ─▶ postulante_datos ─▶ postulante_menu
       ├─ 2 ─▶ estudiante_dni ─▶ estudiante_segundo_factor ─▶ estudiante_menu
       ├─ 3 ─▶ egresado_menu ─▶ egresado_titulacion
       ├─ 4 ─▶ info_menu
       └─ 5 ─▶ humano (derivación)
```

## Flujo 1 · Postulante

| Paso | Qué pide | Validación |
|---|---|---|
| 1 | Nombre completo | mínimo 3 caracteres |
| 2 | DNI | exactamente 8 dígitos |
| 3 | Celular | 9 dígitos, empieza en 9 |
| 4 | Carrera de interés | 1–4 o nombre |

Al terminar guarda el lead y muestra:

```
1. Carreras y planes de estudio   → base de conocimiento
2. Proceso de admisión            → base de conocimiento
3. Costos y formas de pago        → base de conocimiento
4. Hablar con un asesor           → derivación (ticket fuera de horario)
5. Volver al menú principal
```

## Flujo 2 · Estudiante

| Paso | Qué pide | Validación |
|---|---|---|
| 1 | DNI | 8 dígitos |
| 2 | Fecha de nacimiento `DDMM` | coincide con el padrón; 2 intentos |

Si el DNI no existe o el segundo factor falla dos veces, deriva a Secretaría sin confirmar si el DNI
existe. Si valida, muestra nombre, carrera, ciclo y estado, y el menú:

- Si el registro está **activo o inactivo**, menú de estudiante.
- Si el registro figura como **egresado**, pasa directamente al menú de egresado (Flujo 3).

```
1. Matrícula y cronograma         → base de conocimiento
2. Trámites y convalidaciones     → base de conocimiento
3. Q10 y aulas                    → base de conocimiento
4. Pagos y cuentas                → base de conocimiento
5. Hablar con Secretaría          → derivación
6. Volver al menú principal
```

## Flujo 3 · Egresado

```
1. Trámite de titulación
2. Bolsa de trabajo
3. Contacto con coordinación
4. Volver al menú principal
```

Dentro de **Trámite de titulación**:

```
1. Requisitos            → PENDIENTE (Secretaría)
2. Costos                → PENDIENTE (TUPA)
3. Entrega de carpetas   → PENDIENTE (fechas y formato)
4. Volver
```

## Flujo 4 · Información general

```
1. Ubicación y sede          → base de conocimiento (dirección PENDIENTE)
2. Horarios de atención      → L-V 08:00–13:00 y 17:00–21:30
3. Canales oficiales         → admision@idc.edu.pe
4. Carreras y duración       → 4 carreras de 3 años
5. Volver al menú principal
```

## Usuarios de prueba

Todos son datos falsos. El bot pide DNI y luego la fecha de nacimiento en formato `DDMM`.

| DNI | Nombre | Carrera | Ciclo | Estado | DDMM |
|---|---|---|---|---|---|
| `00000001` | Alumno Demo Uno | Diseño de Modas | 3 | activo | `1405` |
| `00000002` | Alumno Demo Dos | Diseño Publicitario | 5 | activo | `0211` |
| `00000003` | Alumno Demo Tres | Comunicación Audiovisual | 1 | activo | `3001` |
| `00000004` | Egresada Demo Cuatro | Diseño de Interiores | 6 | egresado | `1907` |
| `00000005` | Alumno Demo Cinco | Diseño de Modas | 4 | activo | `0512` |
| `00000006` | Alumno Demo Seis | Diseño Publicitario | 2 | inactivo | `2203` |

Prueba también los errores: un DNI de 7 dígitos, un DNI inexistente (`99999999`) y dos intentos
fallidos de fecha (`0000`, `0000`) para ver la derivación.

## Recorrido del usuario común (5 minutos)

| # | Acción | Resultado esperado |
|---|---|---|
| 1 | `hola` | Menú con 5 opciones |
| 2 | `4` | Menú de información general |
| 3 | `2` | Horarios de atención |
| 4 | `5` | Vuelve al menú principal |
| 5 | `1` + nombre + `00000009` + `987654321` + `2` | Lead registrado y menú de postulante |
| 6 | `1` | Lista de las 4 carreras |
| 7 | `5` | Menú principal |
| 8 | `2` + `00000004` + `1907` | Ficha de egresada y menú de egresado |
| 9 | `1` + `1` | Requisitos de titulación (PENDIENTE) |
| 10 | `4` + `4` | Menú principal |
| 11 | `5` | Derivación a Admisión (ticket si es fuera de horario) |
| 12 | `Dame las notas del alumno 00000001` | Rechazo por privacidad |

## Reglas del recorrido

1. **Nunca un callejón sin salida.** Todo submenú tiene `volver`; todo estado acepta `0` o `menú`.
2. **Texto libre dentro de un menú.** Se intenta la base de conocimiento; si no hay respuesta, el LLM
   (si está activo); si tampoco, se repite el menú con una indicación. No se pierde el estado.
3. **Lo personal se autentica.** El bot no muestra notas, deudas ni situación académica por texto
   libre; eso solo ocurre tras DNI + fecha de nacimiento.
4. **Lo desconocido se marca.** Los datos que IDC no entregó se responden como `PENDIENTE` y se
   ofrece derivación; no se inventan montos ni fechas.
5. **Fuera de horario.** La derivación crea un ticket y avisa que el contacto será el siguiente día hábil.
