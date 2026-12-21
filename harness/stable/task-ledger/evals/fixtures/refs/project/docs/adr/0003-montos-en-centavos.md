# ADR 0003: montos en centavos enteros

## Decisión

Todos los montos se guardan y se calculan como centavos enteros. Un descuento porcentual se redondea
hacia abajo al centavo entero. Solo las vistas convierten centavos a texto, con `formatCents`.

## Motivo

Evitar errores de redondeo con decimales binarios.
