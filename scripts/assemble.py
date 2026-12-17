"""Arma index.html autocontenido (librerías, mapa, logo y datos adentro).

Uso, desde la raíz del repo:  npm install  &&  python3 scripts/assemble.py
"""
import base64

V = "node_modules/"


def safe(s):
    return s.replace("</script", "<\\/script")


t = open("src/template.html", encoding="utf-8").read()
parts = {
    "__D3__": safe(open(V + "d3/dist/d3.min.js", encoding="utf-8").read()),
    "__TOPO__": safe(open(V + "topojson-client/dist/topojson-client.min.js", encoding="utf-8").read()),
    "__WORLD__": open(V + "world-atlas/countries-110m.json", encoding="utf-8").read(),
    "__LOGO__": base64.b64encode(open("assets/logo-bid-pti.png", "rb").read()).decode(),
    "__DATA__": open("data/pti.json", encoding="utf-8").read().replace("</", "<\\/"),
}
for k, v in parts.items():
    t = t.replace(k, v)
open("index.html", "w", encoding="utf-8").write(t)
print("index.html:", len(t), "caracteres")
