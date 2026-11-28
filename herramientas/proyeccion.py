#!/usr/bin/env python3
"""Ezchema · cálculo de proyección para un cuarto + borrador .json (formato v: 4, Ezchema v0.43 o más nuevo).

Uso:  python3 proyeccion.py config.json  salida-base
Escribe salida-base.json (proyecto de Ezchema) y salida-base.md (informe).

Configuraciones:
  "esquina": un proyector por muro, de frente, las dos imágenes se juntan en la esquina (sin blending).
  "muro":    N proyectores lado a lado sobre un muro, con traslape de blending.

Coordenadas de la planta: el cuarto empieza en la esquina superior izquierda.
Muro A = muro de arriba (a lo ancho). Muro B = muro de la izquierda (a lo fondo).
Parte de la colección Alchemy of Meaning (Alquimia del Significado). GPL-3.0.
"""
import json, math, sys, copy, zlib, base64

APP_URL = 'https://hectorcruz.com.mx/app/esquema/'

def enlace(doc, base=APP_URL):
    """Enlace que abre el proyecto directo en Ezchema v0.44+: JSON compacto, deflate raw, base64url (#p=z.…)."""
    raw = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return base + '#p=z.' + base64.urlsafe_b64encode(c.compress(raw) + c.flush()).decode().rstrip('=')

ASP = {'16:9': 9 / 16, '16:10': 10 / 16, '4:3': 3 / 4}

def r2(v): return round(v, 2)

def calc(cfg):
    C = cfg['cuarto']; P = cfg['proyector']; modo = cfg.get('configuracion', 'esquina')
    resX, resY = P.get('res', [1920, 1080]); asp = resY / resX
    trMin = float(P['trMin']); trMax = float(P.get('trMax', trMin))
    hol = float(cfg.get('holguraTrasera', 0.5))      # de la lente al muro de atrás (cuerpo + cables)
    h3 = float(P.get('alturaLente', C['alto'] - 0.2)) # lente colgada, invertida
    out = {'modo': modo, 'resX': resX, 'resY': resY, 'asp': asp, 'h3': h3, 'avisos': []}
    if modo == 'esquina':
        dmax = min(C['fondo'], C['ancho']) - hol
        d = dmax; W = d / trMin
        Lmin = min(C['ancho'], C['fondo'])
        if W > Lmin:                                   # la imagen cubriría más que el muro: se acerca
            W = Lmin; d = W * trMin
        tr = d / W; H = W * asp
        n = 2; canvasW = 2 * resX; overlap = 0
    else:
        n = int(cfg.get('n', 2)); b = float(cfg.get('blend', 0.15))
        L = C['ancho']; dmax = C['fondo'] - hol
        W = L / (n - (n - 1) * b); d = W * trMin
        if d > dmax:
            d = dmax; W = d / trMin
            out['avisos'].append(f'Con {n} proyectores no se cubre el muro completo: el cuarto no da la distancia.')
        tr = d / W; H = W * asp
        overlap = round(b * resX); canvasW = n * resX - (n - 1) * overlap
    if H > C['alto']:
        out['avisos'].append('La imagen es más alta que el muro; reduce la distancia o usa zoom.')
    hpu = asp / tr                                     # alto de imagen por metro de distancia
    top = cfg.get('imagenArriba')
    if top is None: top = min(C['alto'] - 0.25, h3 - 0.05)
    sv = ((top - h3) / d) / hpu - 0.5                  # lens shift vertical (fracción) para que la imagen llegue a "top"
    bottom = top - H
    if bottom < 0: out['avisos'].append('La imagen toca el piso: baja la altura o acerca los proyectores.')
    z = 100 if trMax == trMin else max(0, min(100, (trMax - tr) / (trMax - trMin) * 100))
    lm = float(P.get('lm', 3000)); lux = lm / (W * H)
    # zona de sombra: donde el borde bajo del haz pasa por debajo de una cabeza de 1.75 m
    bslope = (-0.5 + sv) * hpu
    s_sh = (1.75 - h3) / bslope if bslope < 0 else None
    sombra = max(0, d - s_sh) if s_sh is not None else 0
    out.update(dict(n=n, d=r2(d), W=r2(W), H=r2(H), tr=r2(tr), zoom=round(z), lsv=round(sv * 100), top=r2(top), bottom=r2(bottom),
                    lux=round(lux), pxm=round(resX / W), canvasW=canvasW, canvasH=resY, overlap=overlap, sombra=r2(sombra),
                    ratio=r2(canvasW / resY), ratioTxt=(f'{canvasW // math.gcd(canvasW, resY)}:{resY // math.gcd(canvasW, resY)}' if resY // math.gcd(canvasW, resY) <= 20 else f'{canvasW / resY:.2f}:1'), trMin=trMin, trMax=trMax, lm=lm, hol=hol))
    return out

# ---------- plantillas (copiadas del formato v: 4) ----------
BASE = {"model": "", "qty": 1, "provee": "", "notes": "", "url": "", "ins": [], "outs": [], "layer": "L1"}
def node(**k): n = copy.deepcopy(BASE); n.update(k); return n
def note(i, x, y, text, w=520): return node(id=i, key='note', cls='note', t='note', x=x, y=y, label='Caja de texto', text=text, w=w, fs=12.5, align='left', fill='#ffffff', fillOp=0, stroke='#141517', strokeOp=0, sw=1)
def rect(i, x, y, w, h, text, m3='piso', fillOp=7, tc='#60666E', **k):
    return node(id=i, key='sp-stage', cls='shape', t='shrect', x=x, y=y, label=text, shape='rect', w=w, h=h, sides=6, fill='#141517', fillOp=fillOp, stroke='#141517', strokeOp=70, sw=1.5, dash=False, head='none', dim=False, text=text, fs=13, tc=tc, m3=m3, noList=True, **k)
def wall(i, x, y, w, h, text, alto): return node(id=i, key='sh-line', cls='shape', t='shline', x=x, y=y, label=text, shape='line', w=w, h=h, sides=6, fill='#141517', fillOp=0, stroke='#141517', strokeOp=85, sw=3, dash=False, head='none', dim=False, text=text, fs=11, tc='#141517', m3='muro', z3=0, h3=alto, noList=True)
def beamer(i, x, y, ang, label, R, P, **k):
    return node(**k, id=i, key='beamer', cls='beamer', t='beamer', x=x, y=y, label=label, model=P.get('modelo', ''), noList=True, lens='std', trMin=R['trMin'], trMax=R['trMax'], zoom=R['zoom'], lm=R['lm'], dist=R['d'], ang=ang, bw=0.4, bd=BD, aspect=P.get('aspect', '16:9'), h3=R['h3'], tilt=0, lsv=R['lsv'], lsh=0, resX=R['resX'], resY=R['resY'])
def card(i, key, t, x, y, label, model, ins, outs, **k): return node(id=i, key=key, cls='device', t=t, x=x, y=y, label=label, model=model, ins=ins, outs=outs, **k)
def fig(i, key, fk, x, y, alt, label): return node(id=i, key=key, cls='fig', t='fig', x=x, y=y, label=label, fk=fk, alt=alt, ang=0, noList=True)
BD = 0.35   # fondo del cuerpo del proyector en planta (m)

def build(cfg, R):
    C = cfg['cuarto']; P = cfg['proyector']; S = float(cfg.get('escala', 75.59))   # 1:50
    pr = cfg.get('proyecto', {})
    x0, y0 = 1000, 70                                   # esquina del cuarto (en la hoja 2)
    A, F = C['ancho'] * S, C['fondo'] * S
    nodes, cables = [], []
    nodes.append(rect('s-piso', x0, y0, A, F, f"Cuarto {C['ancho']:g} × {C['fondo']:g} m", m3='piso'))
    nodes += [wall('s-mA', x0, y0, A, 0, 'Muro A', C['alto']), wall('s-mB', x0, y0, 0, F, 'Muro B', C['alto']),
              wall('s-mC', x0 + A, y0, 0, F, 'Muro C', C['alto']), wall('s-mD', x0, y0 + F, A, 0, 'Muro D', C['alto'])]
    d, W = R['d'] * S, R['W'] * S; bd2 = BD * S / 2
    projs = []
    if R['modo'] == 'esquina':
        projs.append(('A', 'Proyector A · muro A', x0 + W / 2, y0 + d + bd2, 0, dict(aim='s-mA', cvg='Principal', cvo=2, blend=0)))
        projs.append(('B', 'Proyector B · muro B', x0 + d + bd2, y0 + W / 2, 270, dict(aim='s-mB', cvg='Principal', cvo=1, blend=0)))
    else:
        step = R['W'] * (1 - cfg.get('blend', 0.15)) * S; total = R['W'] * S + step * (R['n'] - 1); start = x0 + (A - total) / 2 + W / 2
        for k in range(R['n']): projs.append((chr(65 + k), f'Proyector {k + 1} · muro A', start + k * step, y0 + d + bd2, 0, dict(aim='s-mA', cvg='Principal', cvo=k + 1, blend=R['overlap'] if k else 0)))
    for tag, lab, x, y, ang, extra in projs: nodes.append(beamer('b-' + tag, round(x, 1), round(y, 1), ang, lab, R, P, **extra))
    # figuras de escala: una al centro (fuera del haz) y una cerca del muro A (dentro de la zona de sombra)
    nodes.append(fig('f-1', 'f-mujer2', 'mujer', round(x0 + A * .55, 1), round(y0 + F * .62, 1), 1.62, 'Público 1.62 m'))
    nodes.append(fig('f-2', 'f-hombre', 'hombre', round(x0 + A * .58, 1), round(y0 + 1.0 * S, 1), 1.72, 'Público 1.72 m'))
    # diagrama de señal (hoja 1): columnas en el orden del lienzo (izquierda a derecha)
    F = cfg.get('fuente', {}); F = {'label': F} if isinstance(F, str) else F
    sal = F.get('salida', 'HDMI'); CV = cfg.get('conversor'); mont = cfg.get('montaje'); pwr = cfg.get('corriente')
    orden = sorted(projs, key=lambda q: q[5].get('cvo', 0)); nP = len(orden)
    colx = lambda k: 20 + k * 360 if nP <= 2 else 20 + k * (700 // max(1, nP - 1))
    fy = 560 if CV else 460
    src_ins = ['Corriente'] if pwr else []
    nodes.append(card('n-srv', F.get('key', 'mediaserver'), F.get('t', 'server'), 200, fy, F.get('label', 'Media server'), F.get('modelo', cfg.get('fuenteModelo', '')), src_ins, [f'{sal} {k + 1}' for k in range(nP)], provee=F.get('provee', 'Producción'), notes=F.get('notas', '')))
    SW = {'sw-isadora': 'Isadora', 'sw-touchdesigner': 'TouchDesigner', 'sw-resolumearena': 'Resolume Arena', 'sw-madmapper': 'MadMapper', 'sw-qlab': 'QLab', 'sw-pixera': 'PIXERA'}
    for k, sk in enumerate(cfg.get('software', [])):
        nodes.append(node(id=f'n-sw{k}', key=sk, cls='software', t='software', x=470, y=fy + 10 + k * 70, label=SW.get(sk, sk), model=cfg.get('softwareVersion', ''), provee='Producción'))
    walls = {'A': C['ancho'], 'B': C['fondo']}
    for k, (tag, lab, *_r) in enumerate(orden):
        cx = colx(k)
        nodes.append(card('n-p' + tag, 'proj-std', 'projector', cx, 300, lab.split(' · ')[0], P.get('modelo', ''), ['HDMI'] + (['Corriente'] if pwr else []), ['Lente'], lens='std', trMin=R['trMin'], trMax=R['trMax'], lm=R['lm'], provee=cfg.get('provee', ''), notes=f"Colgado de techo e invertido, lente a {R['h3']:g} m; enfocado a su muro a {R['d']:g} m."))
        if CV:
            nodes.append(card('n-cv' + tag, 'adapter', 'adapter', cx, 450, CV.get('label', 'Convertidor'), CV.get('modelo', ''), [CV.get('de', sal)], [CV.get('a', 'HDMI')], provee=CV.get('provee', 'Producción'), fold='c'))
            cables.append({'id': f'c{k + 1}', 'a': {'n': 'n-srv', 's': 'out', 'i': k}, 'b': {'n': 'n-cv' + tag, 's': 'in', 'i': 0}, 'label': '', 'len': CV.get('largoEntrada', ''), 'provee': 'Producción'})
            cables.append({'id': f'c{k + 1}b', 'a': {'n': 'n-cv' + tag, 's': 'out', 'i': 0}, 'b': {'n': 'n-p' + tag, 's': 'in', 'i': 0}, 'label': '', 'len': cfg.get('largoCable', ''), 'provee': 'Producción'})
        else:
            cables.append({'id': f'c{k + 1}', 'a': {'n': 'n-srv', 's': 'out', 'i': k}, 'b': {'n': 'n-p' + tag, 's': 'in', 'i': 0}, 'label': '', 'len': cfg.get('largoCable', ''), 'provee': 'Producción'})
    muros = ['B', 'A'] if R['modo'] == 'esquina' else ['A']
    for j, m in enumerate(muros):
        nodes.append(node(id='n-m' + m, key='gen-surf', cls='surface', t='rear', x=colx(j) if R['modo'] == 'esquina' else 200, y=160, label=f'Muro {m}', mat='Zona de imagen, muro blanco mate', sw=(R['W'] if R['modo'] == 'esquina' else r2(R['W'] * (R['n'] - (R['n'] - 1) * cfg.get('blend', 0.15)))), sh=R['H'], notes=f"Muro de {walls[m]:g} × {C['alto']:g} m", ins=['Proyección'] * (1 if R['modo'] == 'esquina' else R['n']), provee='Teatro / venue'))
    for k, (tag, *_r) in enumerate(projs):
        m = tag if R['modo'] == 'esquina' else 'A'; i = 0 if R['modo'] == 'esquina' else k
        cables.append({'id': f'h{k + 1}', 'a': {'n': 'n-p' + tag, 's': 'out', 'i': 0}, 'b': {'n': 'n-m' + m, 's': 'in', 'i': i}, 'label': '', 'len': '', 'provee': '', 'dist': R['d']})
    yb = fy + 140
    if pwr:
        nC = nP + 1
        nodes.append(card('n-pwr', 'e-multi', 'strip', 20, yb, pwr.get('label', 'Multicontacto') if isinstance(pwr, dict) else 'Multicontacto', '', ['Clavija'], [f'Contacto {k + 1}' for k in range(nC)], provee='Producción', notes=(pwr.get('notas', '') if isinstance(pwr, dict) else '')))
        for k, (tag, *_r) in enumerate(orden):
            cables.append({'id': f'e{k + 1}', 'a': {'n': 'n-pwr', 's': 'out', 'i': k}, 'b': {'n': 'n-p' + tag, 's': 'in', 'i': 1}, 'label': '', 'len': (pwr.get('largo', '') if isinstance(pwr, dict) else ''), 'provee': 'Producción'})
        cables.append({'id': 'e0', 'a': {'n': 'n-pwr', 's': 'out', 'i': nP}, 'b': {'n': 'n-srv', 's': 'in', 'i': 0}, 'label': '', 'len': 2, 'provee': 'Producción'})
    if mont:
        ml = mont if isinstance(mont, dict) else {}
        nodes.append(node(id='n-mnt', key='mount', cls='rigging', t='mount', x=380, y=yb, label=ml.get('label', 'Soporte de techo para proyector'), model=ml.get('modelo', ''), qty=nP, provee=ml.get('provee', 'Producción'), notes=ml.get('notas', 'Soporte universal invertido, con ajuste de inclinación y giro para enfocar a cada muro.'), fold='c'))
        nodes.append(node(id='n-seg', key='safety', cls='rigging', t='safety', x=380, y=yb + 70, label='Cable de seguridad', qty=nP, provee=ml.get('provee', 'Producción'), fold='c'))
    nodes.append(node(id='n-op', key='op-video', cls='person', t='person', x=20 if pwr else 380, y=(yb + 115 if pwr else yb + 140) if (pwr or mont) else fy + 150, label='Operación de video', **({'fold': 'c'} if (pwr or mont) else {})))
    txt = (f"# {pr.get('nombre', 'Proyección')}\n{R['n']} proyectores {R['resX']} × {R['resY']}, {R['lm']:.0f} lm, throw {R['trMin']:g}–{R['trMax']:g}:1.\n"
           f"- Lienzo de entrada: {R['canvasW']} × {R['canvasH']} px ({R['ratioTxt']}, {R['ratio']:g}:1)\n"
           + (f"- Esquina en x = {R['resX']} · izquierda muro B, derecha muro A\n" if R['modo'] == 'esquina' else f"- Blending: {R['overlap']} px entre proyectores\n")
           + f"- Imagen por proyector: {R['W']:g} × {R['H']:g} m a {R['d']:g} m · {R['pxm']} px/m\n- Altura de imagen: {R['bottom']:g} a {R['top']:g} m · lente a {R['h3']:g} m, invertido\n- Brillo aprox. {R['lux']} lux (muro blanco, cuarto oscuro)")
    nodes.insert(0, note('n-nota', 20, -10, txt, 640))
    # hoja 3: mapa de píxeles a escala
    gx, gy, gw = 1900, 120, 680; k = gw / R['canvasW']; gh = R['canvasH'] * k
    nodes.append(note('n-mapa', gx, gy - 70, f"# Lienzo para motion graphics\n{R['canvasW']} × {R['canvasH']} px · {R['ratioTxt']} · 30 o 60 fps", 640))
    if R['modo'] == 'esquina':
        for j, (lab, x) in enumerate([(f"Muro B (izquierdo) · x 0–{R['resX'] - 1}", 0), (f"Muro A (derecho) · x {R['resX']}–{2 * R['resX'] - 1}", R['resX'])]):
            nodes.append(rect(f'm-{j}', round(gx + x * k, 1), gy, round(R['resX'] * k, 1), round(gh, 1), lab, m3='off', fillOp=4 + 6 * j, tc='#141517'))
        nodes.append(note('n-mapa2', gx, gy + gh + 16, f"- Cada mitad: {R['resX']} × {R['resY']} px = {R['W']:g} × {R['H']:g} m en el muro\n- La esquina física cae en x = {R['resX']}: sin traslape ni blending\n- Deja 20–40 px de margen de seguridad a cada lado de la esquina para textos y caras\n- Densidad: {R['pxm']} px/m; la imagen se ve continua al doblar la esquina", 640))
    else:
        step = R['resX'] - R['overlap']
        for j in range(R['n']):
            nodes.append(rect(f'm-{j}', round(gx + j * step * k, 1), gy + j * 4, round(R['resX'] * k, 1), round(gh, 1), f"Proyector {j + 1} · x {j * step}–{j * step + R['resX'] - 1}", m3='off', fillOp=5, tc='#141517'))
        nodes.append(note('n-mapa2', gx, gy + gh + 20, f"- Traslape de blending: {R['overlap']} px entre proyectores vecinos\n- Densidad: {R['pxm']} px/m", 640))
    proj = {"nombre": pr.get('nombre', 'Proyección'), "compania": pr.get('compania', ''), "disenador": pr.get('disenador', 'Héctor Cruz Juárez'), "venue": pr.get('venue', ''), "fecha": pr.get('fecha', ''), "version": pr.get('version', 'borrador 1'), "contacto": "", "logo": "",
            "descripcion": pr.get('descripcion') or (f"Cuarto de {C['ancho']:g} × {C['fondo']:g} m con muros de {C['alto']:g} m. {R['n']} proyectores de {R['lm']:.0f} lúmenes y {R['resX']} × {R['resY']} px, colgados de techo e invertidos, con la lente a {R['h3']:g} m. "
             + (f"Cada proyector va de frente a su muro, a {R['d']:g} m, y las dos imágenes se juntan en la esquina sin blending. " if R['modo'] == 'esquina' else f"Los proyectores van lado a lado frente al muro A, a {R['d']:g} m, con {R['overlap']} px de blending. ")
             + f"Cada imagen mide {R['W']:g} × {R['H']:g} m (de {R['bottom']:g} a {R['top']:g} m de altura). El contenido se entrega en un lienzo de {R['canvasW']} × {R['canvasH']} px. Brillo aproximado de {R['lux']} lux sobre muro blanco; el cuarto debe estar oscuro. Cerca de los muros proyectados (a menos de {R['sombra']:g} m) una persona de pie corta el haz y proyecta sombra."
             + (f" La señal sale de {F.get('label', 'la computadora')}" + (f" ({F['modelo']})" if F.get('modelo') else '') + f" por {sal}" + (f" y pasa por un {CV.get('label', 'convertidor')} para cada proyector" if CV else '') + '.' + (f" Software: {', '.join(SW.get(k, k) for k in cfg.get('software', []))}." if cfg.get('software') else '') + (' Cada proyector va en soporte de techo con cable de seguridad, enfocado a su muro.' if mont else '') + (' Requiere corriente en el techo para los proyectores.' if pwr else '')))}
    pages = [{"id": "pg1", "size": "carta", "orient": "v", "title": "Hoja 1 · Señal", "x": -40, "y": -60},
             {"id": "pg2", "size": "carta", "orient": "v", "title": "Hoja 2 · Planta", "x": 900, "y": -60},
             {"id": "pg3", "size": "carta", "orient": "v", "title": "Hoja 3 · Lienzo", "x": 1840, "y": -60}]
    return {"format": "ezchema", "v": 4, "theme": "claro", "scale": S, "cardScale": 1, "paper": {"size": "carta", "orient": "v"}, "legend": True,
            "layers": [{"id": "L1", "name": "General", "vis": True, "lock": False, "op": 100}], "activeLayer": "L1", "versions": [],
            "project": proj, "pages": pages, "nodes": nodes, "cables": cables}

def report(cfg, R):
    C = cfg['cuarto']; P = cfg['proyector']
    L = [f"# Proyección · {cfg.get('proyecto', {}).get('nombre', '')}", '',
         f"Cuarto {C['ancho']:g} × {C['fondo']:g} m, muros de {C['alto']:g} m. {R['n']} × {P.get('modelo', 'proyector')} {R['resX']} × {R['resY']}, {R['lm']:.0f} lm, throw {R['trMin']:g}–{R['trMax']:g}:1.", '',
         f"- Configuración: {'un proyector por muro, juntos en la esquina, sin blending' if R['modo'] == 'esquina' else 'lado a lado con blending'}",
         f"- Distancia lente–muro: {R['d']:g} m (deja {R['hol']:g} m atrás para cuerpo y cables) · throw usado {R['tr']:g}:1 (zoom {R['zoom']} %)",
         f"- Imagen por proyector: {R['W']:g} × {R['H']:g} m · de {R['bottom']:g} a {R['top']:g} m de altura",
         f"- Lente a {R['h3']:g} m, invertido; lens shift / offset vertical {R['lsv']} %",
         f"- Brillo aprox.: {R['lux']} lux · densidad {R['pxm']} px/m",
         f"- Lienzo de entrada: **{R['canvasW']} × {R['canvasH']} px** ({R['ratioTxt']}, {R['ratio']:g}:1)" + (f", esquina en x = {R['resX']}" if R['modo'] == 'esquina' else f", traslape {R['overlap']} px"),
         f"- Sombra: a menos de {R['sombra']:g} m de los muros proyectados, una persona de 1.75 m corta el haz"]
    if R['modo'] == 'esquina':
        L.append(f"- Posición (desde la esquina): A a {R['W'] / 2:g} m del muro B y {R['d']:g} m del muro A · B a {R['W'] / 2:g} m del muro A y {R['d']:g} m del muro B")
    for a in R['avisos']: L.append(f"- Aviso: {a}")
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); base = sys.argv[2] if len(sys.argv) > 2 else 'proyeccion'
    R = calc(cfg)
    doc = build(cfg, R)
    json.dump(doc, open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    url = enlace(doc, cfg.get('appUrl', APP_URL))
    open(base + '.url.txt', 'w', encoding='utf-8').write(url + '\n')
    open(base + '.md', 'w', encoding='utf-8').write(report(cfg, R) + f'\n[Abrir en Ezchema]({url})\n')
    print(report(cfg, R)); print(f'Enlace ({len(url)} caracteres) en {base}.url.txt')
