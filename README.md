# Todo lo que hace PTI · Constelación y treemaps 2025-2026

Visualización interactiva de las operaciones y cooperaciones técnicas (CT) del sector de Productividad, Comercio e Innovación (PTI) del BID en 2025 y 2026. Tiene dos vistas:

- **Constelación:** un mapa de América Latina y el Caribe donde cada país es un sistema. Las operaciones son planetas (el área es el monto) y las CT son satélites. Responde **dónde** trabaja PTI.
- **Treemaps:** operaciones, CT o donaciones agrupadas por tema, país o tipo, por monto o por cantidad. Responde **en qué y cómo**.

Las dos vistas comparten los filtros: color por división o por tema, divisiones y temas, año, y tipo de operación. Al tocar un país o una celda se abre su ficha.

> **Datos internos y provisorios.** `index.html` y `data/pti.json` llevan la base completa adentro (montos, notas y estados). Subilo a un **repositorio privado**. Ojo con GitHub Pages: en la mayoría de los planes, un sitio de Pages es público aunque el repo sea privado.

## Estructura

```
index.html                 La página lista para abrir: autocontenida, funciona sin conexión
src/template.html          Fuente de la página (HTML, CSS y JS), con marcadores __DATA__, __D3__, etc.
scripts/build_data.py      Lee el Excel de la base y genera data/pti.json
scripts/temas_pti.py       Clasificación "Tema PTI" de referencia (ya cargada en el Sheet)
scripts/assemble.py        Mete librerías, mapa, logo y datos en index.html
data/pti.json              Datos ya procesados (operaciones, CT y líneas de crédito)
assets/logo-bid-pti.png    Logo del sector
package.json               Librerías: d3 7.8.5, topojson-client y world-atlas (mapa base)
```

## Cómo actualizar los datos

La fuente de la verdad es el Google Sheet `Base_PTI_2025-2026_operaciones_y_CT`.

1. En el Sheet: **Archivo › Descargar › Microsoft Excel (.xlsx)**. Guardalo en la raíz del repo, por ejemplo como `base.xlsx`. El `.gitignore` deja afuera los `.xlsx`.
2. Instalá las librerías (una sola vez): `npm install`
3. Generá los datos: `python3 scripts/build_data.py base.xlsx` (necesita `pip install openpyxl`)
4. Armá la página: `python3 scripts/assemble.py`
5. Revisá `index.html` en el navegador, y después hacé commit.

### Reglas de la base para que el armado no se rompa

- Las columnas se leen **por nombre**: se pueden agregar columnas, pero no renombrar ni borrar las que existen (Código, País, División, Estado, Instrumento, Tema PTI, Monto BID (US$), Fecha de aprobación, etc.).
- Las operaciones no se borran. Si se aprueba una, cambiá **Estado** a "Aprobada" y cargá la fecha. Si se cancela, marcala en Estado en vez de borrar la fila.
- **Tema PTI** usa la lista desplegable del Sheet. Los temas van por división (ARD, CTI y TIN); PST y la Gerencia PTI van como "Transversal".
- Cuando llegue un listado nuevo del BID, pegalo en una pestaña aparte y compará antes de reemplazar.

## Cómo se cuenta

- Operaciones y CT se cuentan por separado y no se suman.
- Las líneas de crédito (CCLIP/CLIPP) no se suman; se suman las operaciones aprobadas dentro de ellas.
- Lo que está "por aprobar" se muestra rayado o punteado y no entra en los totales de aprobadas.
- El total de CT de PTI incluye las donaciones de inversión. En los treemaps se pueden ver por separado.
