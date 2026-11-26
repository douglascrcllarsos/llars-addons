"""Esquema SVG del depósito, la bomba y la presión (spec «Panel del complemento»).

La misma imagen va al panel y a HA (entidad `image`). Dos geometrías: «ancho» y
«vertical» (móvil). Estilo de las maquetas de aerotermia de Llars Control;
fuente Rajdhani (OFL) embebida para que se vea igual fuera del panel.

Las animaciones (rotor y agua) llevan un `animation-delay` negativo calculado
con el tiempo de la vista: al refrescar la imagen siguen en la misma fase y
no dan saltos.
"""
import base64
from pathlib import Path

_FUENTE = Path(__file__).parent / "data" / "rajdhani.woff2"
_FUENTE_B64 = base64.b64encode(_FUENTE.read_bytes()).decode() if _FUENTE.exists() else None

PERIODO_ROTOR, PERIODO_FLUJO = 1.2, 0.8

# paleta fija (la imagen lleva su propio fondo oscuro)
BG, BOX, TANK, LINE, MUTED, TEXT = "#171f27", "#0f161c", "#121a21", "#8595a4", "#97a6b4", "#e2e9ef"
INACT, UNIT_LO, FIT, FIT_LINE, COOL = "#2a3540", "#33414d", "#7d8c99", "#b8c4cf", "#6cb5e6"
OK, T_ON, WARN, T_WARN, DANGER, T_ND = "#14b8a6", "#5eead4", "#f59e0b", "#fbbf24", "#f43f5e", "#fda4af"

GEO = {
    "ancho": dict(W=760, H=392, zona=(40, 22), nivel=(40, 34, 190, 54), pres=(520, 34, 160, 54),
                  tank=(40, 100, 190, 232), pump=(370, 312, 2.2), bomba=(296, 196, 148, 62),
                  gauge=(584, 112, 32, 180), fin=712, chips=(40, 356, 640), pie=(720, 386)),
    "vertical": dict(W=380, H=480, zona=None, nivel=(12, 12, 176, 54), pres=(196, 12, 172, 54),
                     tank=(16, 92, 140, 230), pump=(210, 300, 1.6), bomba=(112, 346, 156, 56),
                     gauge=(258, 100, 24, 186), fin=352, chips=(12, 420, 356), pie=(368, 472)),
}

CHIP = {  # fondo, borde, texto
    "mut": ("#1b242d", "#5d6c7b", "#c2ccd5"), "on": ("#123129", OK, T_ON), "ok": ("#16202a", "#2f6d5f", "#8fd9c4"),
    "warn": ("#33270f", WARN, T_WARN), "bad": ("#3a1820", DANGER, T_ND),
}
ESTADO = {"espera": "EN ESPERA", "marcha": "EN MARCHA", "nivel_bajo": "NIVEL BAJO"}


def _n(v, d=1) -> str:
    return "—" if v is None else f"{float(v):.{d}f}".replace(".", ",")


def _edad(seg) -> str:
    if seg is None:
        return "—"
    seg = int(seg)
    return f"{seg} s" if seg < 60 else f"{seg // 60} min" if seg < 3600 else f"{seg // 3600} h"


def _escala_presion(v: dict) -> float:
    """Tope de la columna de presión: el doble del paro, redondeado a par, mínimo 4 bar."""
    tope = max(4.0, v["paro"] * 2)
    return float(int(tope + 1.999) // 2 * 2)


def _chips(v: dict, x0: float, y0: float, ancho: float) -> str:
    lista = []
    if v["simulador"]:
        lista.append(("SIMULADOR", "warn"))
    lista.append(("MODO: AUTOMÁTICO" if v["modo"] == "automatico" else "MODO: APAGADO", "mut"))
    if v.get("sin_control"):
        lista.append(("SIN CONTROL", "bad"))
    elif v["estado"] in ESTADO:
        lista.append((ESTADO[v["estado"]], {"marcha": "on", "nivel_bajo": "warn"}.get(v["estado"], "mut")))
    an, ap = v["averia_nivel"], v["averia_presion"]
    lista.append(("SENSORES AVERIADOS", "bad") if an and ap else ("SENSOR DE NIVEL AVERIADO", "bad") if an
                 else ("SENSOR DE PRESIÓN AVERIADO", "bad") if ap else ("SENSORES OK", "ok"))
    x, y, out = x0, y0, []
    for texto, c in lista:
        w = len(texto) * 7.4 + 26
        if x + w > x0 + ancho:
            x, y = x0, y + 30
        f, b, t = CHIP[c]
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="24" rx="12" fill="{f}" stroke="{b}"/>'
                   f'<text class="chip" x="{x + w / 2:.1f}" y="{y + 16}" text-anchor="middle" fill="{t}">{texto}</text>')
        x += w + 8
    return "".join(out)


def svg(v: dict, geometria: str = "ancho") -> str:
    G = GEO[geometria]
    k = geometria[0]
    tx, ty, tw, th = G["tank"]
    px, py, ps = G["pump"]
    gx, gy, gw, gh = G["gauge"]
    bx, by, bw, bh = G["bomba"]
    W, H = G["W"], G["H"]
    tope = _escala_presion(v)
    nmax = v["nivel_max"] or 1

    def y_nivel(cm):
        return ty + th - 3 - max(0.0, min(cm, nmax)) / nmax * (th - 6)

    def y_pres(b):
        return gy + gh - 2 - max(0.0, min(b, tope)) / tope * (gh - 4)

    fase_r = -(v["t"] % PERIODO_ROTOR)
    fase_f = -(v["t"] % PERIODO_FLUJO)
    on, bombea = v["rele"], v["bombea"]
    acc, vane = (COOL, FIT_LINE) if bombea else (INACT, MUTED)
    rot = f"animation:girar {PERIODO_ROTOR}s linear infinite;animation-delay:{fase_r:.2f}s" if bombea else ""
    flujo = f"animation:flujo {PERIODO_FLUJO}s linear infinite;animation-delay:{fase_f:.2f}s" if bombea else ""

    def caja(r, nombre, valor, ma, unidad, averiada):
        x, y, w, h = r
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{BOX}" stroke="{DANGER if averiada else COOL}" stroke-width="1.5"/>'
                f'<text class="lbl" x="{x + 12}" y="{y + 16}">{nombre}</text>'
                f'<text class="val" x="{x + 12}" y="{y + 44}">{valor}<tspan class="u" dx="3">{unidad}</tspan></text>'
                f'<text class="val3" x="{x + w - 10}" y="{y + 44}" text-anchor="end">{ma}<tspan class="u" dx="2">mA</tspan></text>')

    def tubo(d):
        return (f'<path d="{d}" fill="none" stroke="{UNIT_LO}" stroke-width="14"/>'
                f'<path d="{d}" fill="none" stroke="{FIT}" stroke-width="8"/>'
                f'<path d="{d}" fill="none" stroke="{COOL}" stroke-width="4" stroke-dasharray="7 9" '
                f'stroke-linecap="round" opacity="{1 if bombea else 0}" style="{flujo}"/>')

    an, ap = v["averia_nivel"], v["averia_presion"]
    nivel, pres = v["nivel"], v["presion"]
    y_agua = y_nivel(nivel if nivel is not None else 0)
    partes = []
    fuente = (f'@font-face{{font-family:"Rajdhani";font-weight:500 700;src:url(data:font/woff2;base64,{_FUENTE_B64}) format("woff2")}}'
              if _FUENTE_B64 else "")
    partes.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="Esquema del depósito, la bomba y la presión"><style>{fuente}'
        f'text{{font-family:"Rajdhani","Segoe UI",sans-serif;fill:{TEXT}}}'
        f'.zona{{font-size:14px;font-weight:700;fill:{MUTED};letter-spacing:2.5px}}'
        f'.lbl{{font-size:10px;font-weight:600;fill:{MUTED};letter-spacing:1.2px}}'
        f'.val{{font-size:24px;font-weight:700}}.val3{{font-size:13px;font-weight:700}}'
        f'.u{{font-size:11px;fill:{MUTED};font-weight:500}}.chip{{font-size:11px;font-weight:700;letter-spacing:1px}}'
        f'.pie{{font-size:10px;fill:{MUTED};letter-spacing:.5px}}.tick{{font-size:11px;fill:{MUTED}}}'
        f'.rot{{transform-box:fill-box;transform-origin:center}}'
        f'@keyframes girar{{to{{transform:rotate(360deg)}}}}@keyframes flujo{{to{{stroke-dashoffset:-16}}}}'
        f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<defs><linearGradient id="agua{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f6d93"/>'
        f'<stop offset="1" stop-color="#1a3d55"/></linearGradient>'
        f'<linearGradient id="pared{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3d4956"/>'
        f'<stop offset=".35" stop-color="#8d9aa7"/><stop offset=".65" stop-color="#5f6d7a"/><stop offset="1" stop-color="#2f3a45"/></linearGradient>'
        f'<radialGradient id="rodete{k}" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#26323d"/>'
        f'<stop offset="1" stop-color="#0e151b"/></radialGradient></defs>'
        f'<rect width="{W}" height="{H}" rx="10" fill="{BG}"/>')
    if G["zona"]:
        partes.append(f'<text class="zona" x="{G["zona"][0]}" y="{G["zona"][1]}">DEPÓSITO</text>')
    partes.append(caja(G["nivel"], f'NIVEL · AI{v["ai_nivel"]}', _n(nivel, 0), _n(v["ma_nivel"]), "cm", an))
    partes.append(caja(G["pres"], f'PRESIÓN · AI{v["ai_presion"]}', _n(pres), _n(v["ma_presion"]), "bar", ap))

    # depósito
    y_min, y_rea = y_nivel(v["minimo"]), y_nivel(v["rearme"])
    partes.append(
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" fill="{TANK}"/>'
        f'<rect x="{tx + 3}" y="{y_agua:.1f}" width="{tw - 6}" height="{max(0.0, ty + th - 3 - y_agua):.1f}" '
        f'fill="url(#agua{k})" opacity="{0.25 if an else 1}"/>'
        f'<line x1="{tx + 3}" x2="{tx + tw - 3}" y1="{y_agua:.1f}" y2="{y_agua:.1f}" stroke="{COOL}" stroke-width="2" opacity="{0.25 if an else 1}"/>'
        f'<path d="M{tx} {ty} V{ty + th} H{tx + tw} V{ty}" fill="none" stroke="url(#pared{k})" stroke-width="5"/>'
        f'<line x1="{tx + 3}" x2="{tx + tw - 3}" y1="{y_rea:.1f}" y2="{y_rea:.1f}" stroke="{WARN}" stroke-width="1.5" stroke-dasharray="6 4"/>'
        f'<line x1="{tx + 3}" x2="{tx + tw - 3}" y1="{y_min:.1f}" y2="{y_min:.1f}" stroke="{DANGER}" stroke-width="1.5" stroke-dasharray="6 4"/>'
        f'<text class="lbl" x="{tx + 9}" y="{y_rea - 5:.1f}">REARME {_n(v["rearme"], 0)} cm</text>'
        f'<text class="lbl" x="{tx + 9}" y="{y_min - 5:.1f}">MÍNIMO {_n(v["minimo"], 0)} cm</text>')

    # tuberías, brida final y bomba
    fl = 20 * ps
    partes.append(tubo(f"M{tx + tw} {py} H{px - fl}") + tubo(f"M{px + fl} {py} H{G['fin']}"))
    partes.append(f'<rect x="{G["fin"] - 2}" y="{py - 12}" width="8" height="24" rx="1.5" fill="{UNIT_LO}" stroke="{FIT_LINE}" stroke-width="1.5"/>')
    enlace = (py + 16 * ps, by) if by > py else (by + bh, py - 11 * ps)
    partes.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="{BOX}" stroke="{OK if on else LINE}" stroke-width="1.5"/>'
        f'<text class="lbl" x="{bx + 12}" y="{by + 16}">BOMBA</text>'
        f'<text class="val" x="{bx + 12}" y="{by + 44}" fill="{T_ON if on else TEXT}" style="fill:{T_ON if on else TEXT}">{"EN MARCHA" if on else "PARADA"}</text>'
        f'<line x1="{px}" x2="{px}" y1="{enlace[0]:.1f}" y2="{enlace[1]:.1f}" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="3 3"/>'
        f'<g transform="translate({px} {py}) scale({ps})">'
        f'<path d="M-7 10 L-10 16 L10 16 L7 10 Z" fill="{UNIT_LO}" stroke="{LINE}" stroke-width="1" stroke-linejoin="round"/>'
        f'<rect x="-20" y="-6" width="12" height="12" fill="{FIT}" stroke="{FIT_LINE}" stroke-width=".8"/>'
        f'<rect x="8" y="-6" width="12" height="12" fill="{FIT}" stroke="{FIT_LINE}" stroke-width=".8"/>'
        f'<rect x="-21" y="-8" width="4" height="16" rx="1" fill="{UNIT_LO}" stroke="{FIT_LINE}" stroke-width=".8"/>'
        f'<rect x="17" y="-8" width="4" height="16" rx="1" fill="{UNIT_LO}" stroke="{FIT_LINE}" stroke-width=".8"/>'
        f'<circle r="11" fill="url(#rodete{k})" stroke="{acc}" stroke-width="2"/>'
        f'<g class="rot" fill="none" stroke="{vane}" stroke-width="1.3" stroke-linecap="round" style="{rot}">'
        '<path d="M2.4 0 Q5.2 1.5 3.5 6.5"/><path d="M1.5 1.9 Q2.1 5 -2.9 6.8"/><path d="M-.5 2.3 Q-2.6 4.7 -7.1 1.9"/>'
        '<path d="M-2.2 1 Q-5.3 .9 -6 -4.4"/><path d="M-2.2 -1 Q-4 -3.6 -.3 -7.4"/><path d="M-.5 -2.3 Q.3 -5.4 5.6 -4.8"/>'
        '<path d="M1.5 -1.9 Q4.4 -3.1 7.3 1.4"/></g>'
        f'<circle r="2.2" fill="{vane}"/></g>')

    # manómetro con la ventana arranque–paro
    y_par, y_arr = y_pres(v["paro"]), y_pres(v["arranque"])
    ticks = "".join(f'<text class="tick" x="{gx - 6}" y="{y_pres(b) + 4:.1f}" text-anchor="end">{_n(b, 0)}{" bar" if b == tope else ""}</text>'
                    for b in (0, tope / 3, 2 * tope / 3, tope))
    columna = ""
    if pres is not None:
        yv = y_pres(pres)
        columna = (f'<rect x="{gx + gw / 2 - 8}" y="{yv:.1f}" width="16" height="{max(0.0, gy + gh - 2 - yv):.1f}" rx="2" '
                   f'fill="url(#agua{k})" stroke="{COOL}"/>')
    partes.append(
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="4" fill="{BOX}" stroke="{LINE}" stroke-width="1.5"/>'
        f'<rect x="{gx + 1}" y="{y_par:.1f}" width="{gw - 2}" height="{y_arr - y_par:.1f}" fill="{COOL}" opacity=".28"/>'
        f'{columna}{ticks}'
        f'<line x1="{gx - 4}" x2="{gx + gw + 6}" y1="{y_par:.1f}" y2="{y_par:.1f}" stroke="{OK}" stroke-width="2" stroke-dasharray="5 3"/>'
        f'<line x1="{gx - 4}" x2="{gx + gw + 6}" y1="{y_arr:.1f}" y2="{y_arr:.1f}" stroke="{WARN}" stroke-width="2" stroke-dasharray="5 3"/>'
        f'<text class="lbl" x="{gx + gw + 10}" y="{y_par - 4:.1f}">PARO {_n(v["paro"])}</text>'
        f'<text class="lbl" x="{gx + gw + 10}" y="{y_arr + 12:.1f}">ARRANQUE {_n(v["arranque"])}</text>'
        f'<line x1="{gx + gw / 2}" x2="{gx + gw / 2}" y1="{gy + gh}" y2="{py - 7}" stroke="{LINE}" stroke-width="3"/>')

    partes.append(_chips(v, *G["chips"]))
    partes.append(f'<text class="pie" x="{G["pie"][0]}" y="{G["pie"][1]}" text-anchor="end">Hace {_edad(v["hace_s"])}</text>')
    if not v["conectado"]:
        partes.append(
            f'<rect width="{W}" height="{H}" fill="#0b1015" opacity=".72"/>'
            f'<rect x="{W / 2 - 130}" y="{H / 2 - 31}" width="260" height="62" rx="8" fill="{BOX}" stroke="{DANGER}" stroke-width="1.5"/>'
            f'<text x="{W / 2}" y="{H / 2 - 3}" text-anchor="middle" style="font-size:18px;font-weight:700;letter-spacing:2px;fill:{T_ND}">SIN CONEXIÓN</text>'
            f'<text class="pie" x="{W / 2}" y="{H / 2 + 17}" text-anchor="middle">'
            + ("Todavía sin datos del MA01" if v["hace_s"] is None else f'Último dato hace {_edad(v["hace_s"])} · la salida se queda como está')
            + '</text>')
    partes.append("</svg>")
    return "".join(partes)
