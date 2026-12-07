# Balanceo

Aplicación web estática para consultar movimientos financieros a partir de un CSV. La versión web está publicada en:

**https://waos-finanzas.vercel.app**

## Uso

Abre `index.html` en un navegador o visita el enlace de producción. Selecciona o arrastra un CSV, elige el titular y genera el informe. La aplicación muestra saldos, ingresos, egresos, flujo neto, una estimación del GMF y una proyección orientativa; permite descargar el informe en texto y la gráfica en PNG.

El CSV debe incluir las columnas `fecha`, `tipo`, `monto_cop` y `saldo_cop`. También admite `id_transaccion`, `categoria`, `descripcion` y `titular`. Se aceptan separadores por coma o punto y coma.

## Privacidad

La página procesa el archivo en el navegador; no se envían los movimientos a un servidor ni se guardan en la aplicación. No subas archivos CSV con información financiera, datos personales ni credenciales al repositorio.

El archivo de ejemplo `Datos.csv` se excluye de Git y del despliegue. El informe Word y las capturas generadas también se excluyen porque pueden contener información financiera.

## Archivos

- `index.html`: aplicación web publicada en Vercel.
- `Sin título0.py`: versión original de escritorio; requiere `pandas`, `matplotlib` y un `Datos.csv` local, que no se incluye en el repositorio.
- `.vercelignore`: excluye datos de prueba y archivos locales del despliegue.
