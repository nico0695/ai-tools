---
id: TL-001
type: feature
status: closed
closure_reason: completed
updated_at: 2026-11-20
refs:
  - kind: code
    target: ../../project/src/money/format.js
    label: formatCents converts integer cents to text with $, comma decimal and two decimals
  - kind: code
    target: ../../project/src/cart/cart-view.js
    label: renderCart lists the items and the Total line formatted with formatCents
  - kind: code
    target: ../../project/src/cart/cart.js
    label: subtotal and total of the cart in cents
  - kind: doc
    target: ../../project/docs/product.md
    label: amount format in the Carrito section
---

# Formato de montos en el carrito

La vista del carrito muestra los montos con `$`, coma decimal y dos decimales.

## Objective

Mostrar los montos del carrito con el formato del producto.

## Acceptance

- `Total: $1.234,50` para un total de 123450 centavos.

## Validation

- Revisado a mano en la vista del carrito: `Total: $1.234,50` con 123450 centavos.
