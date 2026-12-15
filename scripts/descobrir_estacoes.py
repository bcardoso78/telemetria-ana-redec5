"""Lista as estações TELEMÉTRICAS da ANA nos municípios da REDEC 5 - Sul I,
para você conferir e copiar os códigos para config/estacoes.json.

Uso:  python scripts/descobrir_estacoes.py
(ou pelo GitHub: aba Actions > "Descobrir estações ANA" > Run workflow, e leia o log)
"""
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

MUNICIPIOS = ["ITATIAIA", "RESENDE", "BARRA MANSA", "VOLTA REDONDA", "BARRA DO PIRAÍ"]
URL = "https://telemetriaws1.ana.gov.br/ServiceANA.asmx/HidroInventario"
PARAMS = dict(codEstDE="", codEstATE="", tpEst="1", nmEst="", nmRio="", codSubBacia="",
              codBacia="", nmEstado="RIO DE JANEIRO", sgResp="", sgOper="", telemetrica="")


def buscar(municipio):
    q = urllib.parse.urlencode({**PARAMS, "nmMunicipio": municipio})
    req = urllib.request.Request(f"{URL}?{q}", headers={"User-Agent": "SEDEC-RJ-REDEC5-Monitor/2.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        root = ET.fromstring(r.read())
    linhas = []
    for el in root.iter():
        if el.tag.split("}")[-1] != "Table":
            continue
        c = {x.tag.split("}")[-1]: (x.text or "").strip() for x in el}
        linhas.append((c.get("Codigo", ""), c.get("Nome", ""), c.get("RioNome", c.get("nmRio", "")),
                       c.get("Operando", ""), c.get("Telemetrica", c.get("TipoEstacaoTelemetrica", ""))))
    return linhas


if __name__ == "__main__":
    for m in MUNICIPIOS:
        print(f"\n=== {m} ===")
        try:
            for cod, nome, rio, operando, tele in buscar(m):
                print(f"{cod:>10}  {nome:<40} rio={rio:<22} operando={operando} telemetrica={tele}")
        except Exception as exc:
            print(f"  erro: {exc}")
    print("\nCopie para config/estacoes.json o código da estação no Rio Paraíba do Sul "
          "com telemetrica=1 e operando=1 em cada município.")
