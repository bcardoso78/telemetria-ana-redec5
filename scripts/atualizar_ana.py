"""Coleta a última leitura de vazão e cota das estações telemétricas da ANA
e grava data/ana_redec5.json para a calculadora da REDEC 5 - Sul I.

- Códigos e cotas vêm de config/estacoes.json (uma fonte só).
- Nunca derruba o workflow: se a ANA não responder, mantém o último valor
  válido e marca "erro" na estação (a calculadora mostra o aviso).
- Escolhe a leitura MAIS RECENTE pela data/hora (o webservice não garante ordem).
"""
import json
import os
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAMINHO_CONFIG = os.path.join(RAIZ, "config", "estacoes.json")
CAMINHO_SAIDA = os.path.join(RAIZ, "data", "ana_redec5.json")
URL = ("https://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos"
       "?codEstacao={codigo}&dataInicio={inicio}&dataFim={fim}")
BRT = timezone(timedelta(hours=-3))


def _num(txt):
    txt = (txt or "").strip()
    if not txt:
        return None
    try:
        return float(txt.replace(",", "."))
    except ValueError:
        return None


def _data(txt):
    txt = (txt or "").strip()
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(txt[:19], f)
        except ValueError:
            continue
    return None


def interpretar_xml(xml_bytes):
    """Retorna (vazao, cota, dataHora) da leitura mais recente com valor."""
    root = ET.fromstring(xml_bytes)
    melhor_v = melhor_c = None  # (datetime, valor)
    for el in root.iter():
        if not el.tag.split("}")[-1].startswith("DadosHidrometereologicos"):
            continue
        campos = {c.tag.split("}")[-1]: (c.text or "") for c in el}
        dt = _data(campos.get("DataHora"))
        if dt is None:
            continue
        v, c = _num(campos.get("Vazao")), _num(campos.get("Nivel"))
        if v is not None and (melhor_v is None or dt > melhor_v[0]):
            melhor_v = (dt, v)
        if c is not None and (melhor_c is None or dt > melhor_c[0]):
            melhor_c = (dt, c)
    dts = [x[0] for x in (melhor_v, melhor_c) if x]
    return (
        round(melhor_v[1], 1) if melhor_v else None,
        round(melhor_c[1]) if melhor_c else None,
        max(dts).strftime("%d/%m/%Y %H:%M") if dts else None,
    )


def consultar(codigo, inicio, fim, tentativas=3):
    url = URL.format(codigo=codigo, inicio=inicio, fim=fim)
    ultimo_erro = None
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "SEDEC-RJ-REDEC5-Monitor/2.0"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                return interpretar_xml(resp.read())
        except Exception as exc:  # rede, timeout, XML inválido
            ultimo_erro = exc
            time.sleep(5 * (i + 1))
    raise ultimo_erro


def main():
    with open(CAMINHO_CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)
    anterior = {}
    if os.path.exists(CAMINHO_SAIDA):
        with open(CAMINHO_SAIDA, encoding="utf-8") as f:
            anterior = json.load(f)

    agora = datetime.now(BRT)
    inicio = (agora - timedelta(days=1)).strftime("%d/%m/%Y")
    fim = agora.strftime("%d/%m/%Y")

    saida_est = {}
    for nome, e in cfg["estacoes"].items():
        ant = (anterior.get("estacoes") or {}).get(nome, {})
        item = {
            "codigo": e.get("codigo", ""),
            "cotasRef": e["cotasRef"],
            "cotasConfirmadas": e.get("cotasConfirmadas", False),
            "vazao": ant.get("vazao"), "cota": ant.get("cota"), "dataHora": ant.get("dataHora"),
        }
        if not item["codigo"]:
            item.update(vazao=None, cota=None, dataHora=None, erro="sem código configurado")
        else:
            try:
                v, c, dh = consultar(item["codigo"], inicio, fim)
                if v is None and c is None:
                    item["erro"] = "ANA sem leituras nas últimas 24 h"
                else:
                    item.update(vazao=v if v is not None else item["vazao"],
                                cota=c if c is not None else item["cota"],
                                dataHora=dh or item["dataHora"])
            except Exception as exc:
                item["erro"] = f"falha na consulta: {type(exc).__name__}"
                print(f"[AVISO] {nome} ({item['codigo']}): {exc}")
        saida_est[nome] = item

    santa_cecilia = {}
    for nome, e in (cfg.get("pontosSantaCecilia") or {}).items():
        ant = (anterior.get("santaCecilia") or {}).get(nome, {})
        item = {"codigo": e["codigo"], "descricao": e.get("descricao", ""),
                "vazao": ant.get("vazao"), "dataHora": ant.get("dataHora")}
        try:
            v, _c, dh = consultar(e["codigo"], inicio, fim)
            if v is None:
                item["erro"] = "ANA sem vazão nas últimas 24 h"
            else:
                item.update(vazao=v, dataHora=dh)
        except Exception as exc:
            item["erro"] = f"falha na consulta: {type(exc).__name__}"
            print(f"[AVISO] Santa Cecília {nome} ({e['codigo']}): {exc}")
        santa_cecilia[nome] = item

    payload = {
        "fonte": "ANA - Telemetria (REDEC 5 - Sul I)",
        "atualizadoEm": agora.strftime("%d/%m/%Y %H:%M"),
        # A defluência da UHE Funil NÃO vem da ANA: fica nula e a calculadora
        # mantém o valor digitado/lido do boletim de Furnas.
        "vazaoFunil": None,
        "desvioSantaCeciliaPct": cfg.get("desvioSantaCeciliaPct", 62),
        "capacidadeBombeamento": cfg.get("capacidadeBombeamento", 160),
        "estacoes": saida_est,
        "santaCecilia": santa_cecilia,
    }
    os.makedirs(os.path.dirname(CAMINHO_SAIDA), exist_ok=True)
    with open(CAMINHO_SAIDA, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    ok = sum(1 for e in saida_est.values() if "erro" not in e)
    print(f"JSON gravado: {ok}/{len(saida_est)} estações atualizadas.")


if __name__ == "__main__":
    main()
