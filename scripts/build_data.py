"""Lee la base de PTI (Excel exportado del Google Sheet) y genera data/pti.json.

Uso, desde la raíz del repo:  python3 scripts/build_data.py base.xlsx
El tema sale de la columna "Tema PTI"; si falta, usa una clasificación automática por nombre.
"""
import openpyxl, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter

wb = openpyxl.load_workbook(sys.argv[1], data_only=True)

def d(v):
    return v.strftime("%Y-%m-%d") if hasattr(v, "strftime") else None

RULES = [
    ("Turismo y economía creativa", r"touris|carnival|museum"),
    ("IA y economía digital", r"artificial intelligence|\bAI\b|AI-|\bAIGSD\b|digital transformation|digital economy|digital services|robotics|high-performance computing"),
    ("Agro y desarrollo rural", r"agricult|agri|agro|farm|rural|potato|wheat|sorghum|livestock|cattle|cocoa|coffee|seed|rice|food|vitivinicult|mushroom|mariculture|sanipes|land tenure|fontagro|pastoral|bioinput|harvest|soursop"),
    ("Recursos naturales y clima", r"forest|deforest|climate|blue economy|ocean|conservation|watershed|basin|carbon|disaster|bioeconom|bio-business|amazon|hydrogen|circular|environment|soil|galapagos|resilien"),
    ("Comercio e integración", r"trade|export|customs|border|mercosur|integration|rules of origin|internationali|promargentina|pacific alliance|k-lac|korea|japan|competition authorit|cargo"),
    ("Inversión y logística", r"invest|logistic|postal|authorization|permit|construction|procurement"),
    ("Innovación y talento", r"innovat|science|scientific|technolog|entrepreneur|talent|human capital|metrolog|universit|polytechnic|research|quality|semiconductor"),
]
DEFAULT = "Desarrollo productivo y pymes"

OVERRIDES = {
    "BH-T1138": "Comercio e integración", "HO-T1504": "Comercio e integración",
    "RG-T4772": "Comercio e integración", "RG-T4992": "Comercio e integración",
    "RG-T4782": "Comercio e integración", "RG-T5039": "Comercio e integración",
    "HO-T1500": "Innovación y talento", "PN-T1366": "Innovación y talento",
    "ME-T1562": "Innovación y talento", "RG-T4806": "Innovación y talento",
    "RG-T4550": "Agro y desarrollo rural", "BH-T1149": "Agro y desarrollo rural",
    "BR-T1618": "Agro y desarrollo rural", "RG-T4646": "Agro y desarrollo rural",
    "PR-T1411": "Desarrollo productivo y pymes", "RG-T4749": "Desarrollo productivo y pymes",
    "RG-T4966": "Desarrollo productivo y pymes",
}

def theme(name, code=None):
    if code in OVERRIDES:
        return OVERRIDES[code]
    for t, rx in RULES:
        if re.search(rx, name, re.I):
            return t
    return DEFAULT

ws = wb["Operaciones"]
H = [c.value for c in ws[1]]
ops = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if not r[0]:
        continue
    x = dict(zip(H, r))
    ops.append(dict(
        id=x["Código"], pais=x["País"], div=x["División"], estado=x["Estado"],
        fin=x["Financiamiento"], instr=x["Instrumento"],
        linea=None if x["Línea"] in (None, "—") else x["Línea"],
        tema=x.get("Tema PTI") or x["Tema"], nombre=x["Nombre de la operación"], desc=x["Descripción"],
        monto=x["Monto BID (US$)"], fecha=d(x["Fecha de aprobación"]),
        prevista=d(x["Directorio previsto"]), anio=x["Año"], dato=x["Dato para contar"],
        link=x["Link"], notas=x["Notas"]))

ws = wb["CT"]
H = [c.value for c in ws[1]]
cts = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if not r[0]:
        continue
    x = dict(zip(H, r))
    if not str(x["Estado"]).startswith("Aprobada"):
        continue
    vinc = x["Préstamo vinculado"]
    vid = None
    if vinc and "fuera del universo" not in vinc:
        m = re.match(r"([A-Z]{2}-L\d+)", vinc)
        vid = m.group(1) if m else None
    cts.append(dict(
        id=x["Código"], pais=x["País"], div=x["División"], tipo=x["Tipo"],
        tax=x["Taxonomía"], nombre=x["Nombre (sistema del BID, en inglés)"],
        nombre_es=x["Nombre en español"], fecha=d(x["Primera aprobación"]), anio=x["Año"],
        monto=x["Monto aprobado total (US$)"], fondos=x["Fondos"],
        destacada=x["Destacada"], vinculo=vinc, vinculo_id=vid, link=x["Link"],
        tema=x.get("Tema PTI") or theme(x["Nombre (sistema del BID, en inglés)"], x["Código"])))

lineas = [
    dict(id="AR-O0037", pais="Argentina", nombre="Programa Provincial de Inversiones Estratégicas para el Desarrollo Productivo Rural", techo=600e6, ops=["AR-L1439", "AR-L1438"]),
    dict(id="UR-O1170", pais="Uruguay", nombre="Programa de Desarrollo Productivo de Uruguay a través de la Internacionalización, la Innovación y el Talento", techo=300e6, ops=["UR-L1208", "UR-L1204", "UR-L1214"]),
    dict(id="RG-O1679", pais="Regional", nombre="Integración Regional de los Países de la Cuenca del Plata (aprobada en 2021)", techo=None, ops=["RG-L1175"], paises=["Argentina", "Bolivia", "Brasil", "Paraguay", "Uruguay"]),
]

out = dict(ops=ops, cts=cts, lineas=lineas, corte="Base del 25/11/2026 (operaciones con corte 24/11/2026; CT de noviembre de 2026)")
os.makedirs("data", exist_ok=True)
json.dump(out, open("data/pti.json", "w"), ensure_ascii=False, default=float)

ap = [o for o in ops if o["estado"] == "Aprobada"]
print("ops", len(ops), "aprobadas", len(ap), sum(o["monto"] for o in ap) / 1e6,
      "por aprobar", sum(o["monto"] for o in ops if o["estado"] != "Aprobada") / 1e6)
print("ct", len(cts), sum(c["monto"] for c in cts) / 1e6)
print(Counter(c["tema"] for c in cts))
print("vinculos", [(c["id"], c["vinculo_id"]) for c in cts if c["vinculo_id"]])
if "--lista" in sys.argv:
    for c in cts:
        print(c["tema"][:12], "|", c["id"], c["nombre"][:95])
