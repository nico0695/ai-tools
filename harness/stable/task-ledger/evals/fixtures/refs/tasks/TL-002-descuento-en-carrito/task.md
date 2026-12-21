---
id: TL-002
status: draft
updated_at: 2026-12-01
type: feature
---

# Descuento del cupón en el carrito

Cuando el carrito tiene un cupón, la vista del carrito muestra una línea "Descuento" con el monto
descontado en negativo (por ejemplo `Descuento: -$250,00`) y el total ya descontado, para que el
usuario vea cuánto ahorra. Sin cupón no aparece la línea. El cobro en checkout usa el mismo total
descontado. El cupón llega al carrito ya validado, con un porcentaje entero entre 1 y 100; cargarlo o
validarlo queda fuera de esta tarea.
