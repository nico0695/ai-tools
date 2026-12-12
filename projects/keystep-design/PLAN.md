# Keystep design system web: decisiones, evaluación y plan

Base: `redesign.md` (secciones 1–9), las 11 capturas y el tablero de análisis
(https://claude.ai/artifact/9MSFHHC2KqoTJSUwMsAu5F: análisis por pantalla, validación de tokens y
componentes, 27 decisiones, alternativas visuales).

Alcance de la web: **sirve para ver y probar el diseño, no replica la funcionalidad de la app.**
Usa datos simulados y tiene solo las interacciones necesarias para evaluar cada estado: no parsea MIDI
real, no guarda canciones y no usa Web MIDI.

---

## 1. Decisiones cerradas

| # | Decisión | Respuesta |
| --- | --- | --- |
| A1 | Non-goals | Sin features nuevas; sí los estados UX que faltan (fin, espera, onboarding) |
| A2 | Orientación | Solo landscape |
| A3 | Contenido de la web | Design system completo: fundamentos, componentes, patrones, pantallas en ambos temas, tokens JSON |
| A4 | Stack | Vite + React + TypeScript + Radix + CSS Modules (mismo stack que la app) |
| B1 | Color de marca | Ámbar del hit line, independiente de las manos |
| B2 | Tema por defecto | Dark; Light opcional |
| B3 | Tipografía | Solo Inter Variable (opsz en títulos, tabular-nums) |
| B4 | Íconos | Lucide |
| B5 | Logo | **Rediseñar** (3 direcciones a evaluar) |
| C1 | Manos | Verde / azul ajustados |
| C2 | Estados | Set completo: danger, warning, success, info (+ subtle) |
| C3 | Selección | Fondo neutro elevado + indicador ámbar |
| D1 | Teclado | **20 %** del stage |
| D2 | Barra del Player | **Armar A (una barra) y B (dos filas)** para comparar |
| D3 | Chrome al reproducir | Siempre visible |
| D4 | Guías | **3 variantes de carriles + línea de Do, y 1 de solo línea de Do** |
| D5 | Etiqueta de nota | **Armar A (anclada al pie) y C (centrada en la nota entera)** |
| D6 | Espera y fin | Pulso en hit line + chip "Waiting for E4" + tarjeta de fin |
| E1 | Importar | Botón "Import" en el header + CTA en el vacío |
| E2 | Lista | **Armar A (filas ricas) y B (grid de cards)** |
| E3 | Lote | Pantalla propia |
| E4 | Editor | 2 columnas + acciones fijas |
| E5 | Escala | **Armar las dos: decenas y cientos** |
| F1–F4 | Defaults | Delegados a mí; resueltos en 2.3 |

## 2. Evaluación de las respuestas

### 2.1 Coherencia

- **A1 vs E5-B y E2-B.** "Cientos" (grupos, filtros) y el grid de cards suman comportamiento. Para no romper A1, quedan
  como **alternativas visuales** en la web, marcadas "Exploración", sin lógica real de filtros. La base sigue siendo
  "decenas + lista".
- **B5 (logo nuevo) + B3 (solo Inter).** Son compatibles: el wordmark se dibuja en Inter Bold con opsz display y ajuste
  de tracking. El logo nuevo tiene que funcionar en ámbar sobre oscuro y en claro, y a 16 px (favicon).
- **D1 20 % + D2-B.** Con dos filas el stage del iPad baja de ~725 a ~669 px, así que el teclado queda en ~134 px
  (hoy ~115). Sigue siendo una mejora, pero menor que con la barra A (~145 px). El Lab lo muestra lado a lado.
  `--keyboard-ratio: 0.20` queda como token con clamp 130–200 px, y en el Lab hay un slider (16–25 %) para validar en
  el dispositivo.
- **D5-C (centrada en la nota entera).** Evita el deslizamiento, pero la etiqueta desaparece cuando el centro de una
  nota larga queda fuera de pantalla. Ese es justamente el contraste que hay que evaluar contra A.
- **B1 ámbar + C2 warning.** El warning pasa a coral (#FF8A5B dark / #C2410C light) para no confundirse con la marca.

### 2.2 Contraste medido (WCAG, script en el scratchpad)

| Par | Ratio | Resultado |
| --- | --- | --- |
| Texto / bg (dark · light) | 16.0 · 15.9 | OK |
| Muted / surface (dark · light) | 6.9 · 6.2 | OK |
| Texto sobre ámbar (#1F1600 / #F5C542) | 11.0 | OK en ambos temas |
| Ámbar como indicador / foco sobre dark | 11.5 | OK |
| **Ámbar lleno sobre blanco (borde del botón)** | **1.6** | Falla 3:1 → en light el primario lleva borde #C99A1E o sombra |
| **Mano derecha vs izquierda, luminosidad** (#4CAF50 vs #4A8DF8) | **1.17** | Se distinguen solo por matiz → ajustar |
| Ajuste propuesto (dark: #6BCB77 vs #3568D4) | 2.2 | OK, también se separan por luminosidad |
| Ajuste propuesto (light: #3DAA55 vs #1D4ED8) | 2.3 | OK |
| Texto en nota derecha (#0B1F0E / #6BCB77) | 8.6 | OK |
| **Blanco sobre #3B82F6 actual** | **3.7** | Falla → texto blanco sobre #3568D4 (≥ 4.5) |
| Border-strong dark #5A616C | 2.98 | Falla 3:1 → #646B76 (3.5) |
| Danger / warning / success sobre surface (dark) | 5.3 / 7.3 / 7.6 | OK |
| Danger / warning / success sobre blanco | 5.4 / 5.2 / 5.4 | OK |

### 2.3 Defaults F (resueltos por mí)

- **F1 Destructivo: aceptado.** `Button variant="danger"` relleno solo en la confirmación final; en el menú de fila,
  "Delete" como ítem danger (texto e ícono rojos) separado por un divisor.
- **F2 Chip MIDI: aceptado.** Cuatro estados: conectado (punto success + nombre), sin teclado (punto hueco + "Connect
  keyboard"), esperando permiso (punto neutro con pulso, se desactiva con reduced-motion), denegado o no soportado
  (punto danger). Al tocarlo abre Settings en la sección MIDI.
- **F3 Menos ruido: aceptado con matiz.** La limpieza del título es lógica de la app; la web documenta la regla con
  ejemplos (`2-tracks-out-of-range - In the Hall…mid` → `In the Hall of the Mountain King`) y la muestra en los mocks.
  En el lote, el rango va en una línea resumen ("6 files have notes outside your 61-key range") con un ícono por
  fila. Los avisos se cierran al llegar al resumen.
- **F4 Ayudas visibles: aceptado.** Botón "Shortcuts" (ícono keyboard) en el Player, tooltips con `<Kbd>` y panel de
  acorde con la etiqueta "Chord"/"Notes" y un sufijo legible para casos ambiguos (A5 → "A5 · power").

## 3. Tokens v1 (punto de partida; se afinan en la fase 1)

Mantienen los nombres de la app (`--color-*`, `--space-*`, `--radius-*`) para poder copiarlos tal cual.

| Rol | Dark | Light |
| --- | --- | --- |
| bg | #111317 | #F6F6F3 |
| surface | #1A1D22 | #FFFFFF |
| surface-raised | #23272E | #EFEFEB |
| field | #1F2329 | #FFFFFF |
| border / border-strong | #2C313A / #646B76 | #DCDDD7 / #8E939A |
| text / muted / subtle | #ECEEF1 / #A0A6AF / #858C96 | #191B1F / #5B626C / #6B717A |
| brand / on-brand / brand-strong | #F5C542 / #1F1600 / #F5C542 | #F5C542 / #1F1600 / #8A5A00 |
| hit-line | #F5C542 | #B45309 |
| focus | brand-strong, anillo de 2 px con offset de 2 px | ídem |
| right-hand / shade / on | #6BCB77 / #3E9B4C / #0B1F0E | #3DAA55 / #23803A / #0B1F0E |
| left-hand / shade / on | #3568D4 / #23489E / #FFFFFF | #1D4ED8 / #1E3A8A / #FFFFFF |
| danger · warning · success · info | #F2615A · #FF8A5B · #4CC38A · #7AA7FF | #C2372F · #C2410C · #1D7A45 · #2563EB |
| stage | #0C0E11 | #EEEEEA |
| lane · lane-black · octave-line | según la variante D4 (Lab) | ídem |
| key-wrong | danger al 55 % sobre la tecla | ídem |

Escalas: tipo 12 / 14 / 16 / 20 / 28 / 36 / 48; pesos 400 / 500 / 600 / 700; espaciado 4 px (1, 2, 3, 4, 5, 6, 8, 10,
12); radios 6 / 10 / 16 / full; motion 120 / 200 / 320 ms con `cubic-bezier(.2,.8,.2,1)`; elevación de 2 niveles;
touch target 44 px (48 en el Player); header 64 px; fila de progreso 40 px.

## 4. Mapa de la web

```
/                         Inicio: principios, cómo usar el sitio, tema global, descargas
/foundations/color        Roles en ambos temas, pares de contraste calculados en vivo
/foundations/typography   Escala, pesos, números tabulares
/foundations/spacing      Espaciado, tamaños, touch targets, radios, elevación
/foundations/motion       Duraciones, easing, reduced-motion
/foundations/icons        Mapa glifo Unicode → ícono Lucide
/brand                    3 direcciones de logo, wordmark, ícono de app y favicon
/components/*             Una página por componente con matriz de estados
/patterns                 Header, avisos, confirmación destructiva, vacío / carga / error, formularios
/screens/*                Pantallas con datos simulados, en marco 1440×900 o 1180×820
/player-lab               Canvas de notas con todas las variantes conmutables
/tokens                   tokens.css, themes.css y tokens.json (W3C DTCG) para descargar
```

**Componentes:** Button (primary, secondary, ghost, danger; sm, md, lg; loading), IconButton, Chip/Badge, StatusChip
MIDI, SegmentedControl, Select, TextField/Search, Checkbox, RadioCard, Slider, Progress, Notice (4 tonos), Dialog,
Popover/Menu, Tooltip + Kbd, ScreenHeader, SongRow (lista) y SongCard (grid), EmptyState, ChordPanel, WaitChip,
EndCard.

**Pantallas (estados simulados):**
- Library: vacío con 3 pasos, poblada, sin resultados, menú de fila, diálogo de borrado, overlay de drop, error de
  carga. Alternativas E2 (lista / cards) y E5 (decenas / cientos con grupos y filtros, marcada "Exploración").
- Import por lote: analizando, revisión (con duplicados, sin pistas asignadas y archivo inválido), diálogo Assign
  tracks, guardando, resumen.
- Editor: import con 1, 2 y 4 pistas, archivo inválido, edición, guardando.
- Settings: con dispositivos, sin dispositivo, permiso denegado.
- Storage error: las dos variantes.

**Player Lab** (el corazón de la web, con todos los pain points P1–P4):
- Canvas 2D fuera de React con una canción demo generada (dos manos, acordes, notas largas y cortas) a 60 fps.
- Conmutadores: barra A/B · guías V1/V2/V3/solo-Do · etiqueta pie/centrada · teclado 16–25 % (default 20 %) ·
  61/76/88 teclas · tema · notación C D E / Do Re Mi · modo Auto/Wait.
- Variantes D4:
  - **V1 Carriles completos:** un carril por tecla; las negras más oscuras; línea de Do más marcada.
  - **V2 Carriles de teclas negras:** solo se sombrean los carriles de las negras (repite el dibujo del teclado) +
    línea de Do.
  - **V3 Bandas por grupo:** bandas suaves sobre los grupos de 2 y 3 teclas negras + línea de Do con rótulo (C3, C4…)
    arriba.
  - **V4 Solo línea de Do.**
  - Cada una con un control de intensidad para calibrarla por tema.
- Entrada simulada: clic o toque en las teclas y fila de teclado de la computadora (A S D F…) para probar tecla
  presionada, correcta, incorrecta y wait mode.
- Estados: pausado al inicio, reproduciendo, esperando (pulso + chip), fin (tarjeta Replay / Library), sin MIDI
  (prompt).

## 5. Fases

Ubicación: `projects/keystep-design/` en este repo, rama `claude/hopeful-carson-ezog3e`. Si después agregás el repo
de Keystep, los componentes se portan desde acá.

1. **Base.** Scaffold Vite + React + TS, react-router, Radix (Dialog, Popover, DropdownMenu, Tooltip), lucide-react,
   Inter self-hosted (`@fontsource-variable/inter`). `tokens.css` + `themes.css` v1 (sección 3); script
   `scripts/build-tokens` que genera `tokens.json` (DTCG) desde el CSS; tema persistido en localStorage.
2. **Shell del sitio.** Navegación lateral, selector de tema, componente `DeviceFrame` (1440×900 y 1180×820 escalados)
   para las pantallas y una `StateMatrix` para documentar variantes × estados.
3. **Fundamentos y marca.** Páginas de color (con contraste calculado en vivo), tipo, espaciado, motion e íconos. Tres
   direcciones de logo en SVG: evolución de la metáfora, monograma K + hit line, y "tecla-escalón" (juego con
   key/step). Wordmark, ícono de app y favicon de cada una.
4. **Componentes.** Todos los de la sección 4 con su matriz de estados, ambos temas y foco visible.
5. **Pantallas.** Composición con los componentes y datos simulados (`mocks/songs.ts`, `mocks/batch.ts`), todas las
   alternativas marcadas.
6. **Player Lab.** Renderer en canvas (notas, carriles, hit line, teclado, etiquetas) leyendo los colores de las
   variables CSS, más los conmutadores y la entrada simulada.
7. **QA.** `tsc` + build; capturas con Playwright de cada ruta en 1440 y 1180, dark y light; script de contraste sobre
   los pares de tokens; teclado (tab, foco, Escape) en diálogos y menús; medición de fps en el Lab.
8. **Entrega.** Commit + push a la rama, publicación del build estático como artifact privado para verlo sin correr
   nada, y una lista de qué decidir después de probar (barra A/B, guías V1–V4, etiqueta A/C, lista o cards, logo).

Subagentes: después de las fases 1–2, las fases 3, 4–5 y 6 se pueden repartir en paralelo (marca + fundamentos;
componentes + pantallas; Player Lab) porque trabajan en carpetas separadas y comparten solo los tokens. Yo integro y
hago el QA.

## 6. Pendiente de vos

- Aprobar el plan para empezar la construcción.
- Opcional: agregar el repo de Keystep a la sesión si querés que los nombres de clases y props sigan exactamente los
  de `apps/keystep/src/ui/`.
