"""
Genera los datos de referencia de EcoConsumo (comunas, tarifas, distribuidoras y catálogo) a partir de la
investigación de Bairon (entregables/etapa 3/EcoConsumo_Tarifas.xlsx) y de los pliegos tarifarios oficiales.

Escribe dos archivos con los mismos datos:
  - supabase/seed.sql          para cargar en Supabase (SQL Editor);
  - src/lib/datos/ejemplo.ts   respaldo que usa la aplicación si Supabase no responde.

Uso (desde la raíz del proyecto; requiere openpyxl):
  python supabase/generar_datos.py

Criterios:
  - Precio del kWh: valor neto de TarifasChile para la red aérea (BT1a), con IVA (× 1,19), para que el costo
    estimado sea comparable con la boleta. El cargo por servicio público (≈ 0,9 $/kWh) está exento de IVA;
    aplicarle IVA desvía el precio en menos de 0,2 $/kWh (< 0,1 %).
  - Si una comuna tiene varias variantes de la misma compañía (red aérea o subterránea, sectores), se usa la
    de red aérea, la más común en viviendas; la persona puede corregir el precio con el de su boleta.
  - Compañía principal de una comuna con varias: según PRIORIDAD (las grandes distribuidoras urbanas primero).
  - Cargo fijo mensual (con IVA): pliego oficial cuando se pudo leer; si no, fuente secundaria; si no hay
    fuente, estimación igual al de su grupo (CGE o Saesa), sin fuente, y la aplicación lo indica.
"""
import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parent.parent
XLSX = RAIZ / 'entregables' / 'etapa 3' / 'EcoConsumo_Tarifas.xlsx'
SEED = RAIZ / 'supabase' / 'seed.sql'
EJEMPLO = RAIZ / 'src' / 'lib' / 'datos' / 'ejemplo.ts'
IVA = 1.19

FUENTE_TARIFASCHILE = (
	'TarifasChile. (2026). Analítica de tarifas eléctricas reguladas BT1a [Conjunto de datos, octubre y '
	'noviembre de 2026; valores netos, con IVA agregado por EcoConsumo]. https://tarifaschile.praahub.eu/analitica/'
)
FUENTE_SOLARPRO = (
	'SolarPro Chile. (2026). ¿Qué es BT1, BT2 y BT3? Tarifas eléctricas en Chile 2026 [Cargo fijo según '
	'pliegos de septiembre de 2026]. https://www.solarprochile.com/blog/tarifa-electrica-bt1-bt2-chile'
)
FUENTE_CEC = (
	'Cooperativa de Abastecimiento de Energía Eléctrica Curicó Ltda. (2026). Tarifa de suministro eléctrico: '
	'vigente a contar del 1 de diciembre de 2026. https://www.cecltda.cl/archivos/tarifas/202612/v1.pdf'
)
FUENTE_MMA = (
	'Ministerio del Medio Ambiente. (2022). Manual Estado Verde (p. 20). '
	'https://portalestadoverde.mma.gob.cl/wp-content/uploads/2022/09/Manual-Estado-Verde.pdf'
)

# Nombre en la planilla → (id, nombre visible, cargo fijo mensual con IVA, fuente del cargo fijo o None).
DISTRIBUIDORAS = {
	'Enel': ('enel', 'Enel Distribución', 738.100,
		'Enel Distribución Chile S.A. (2026). Tarifas de suministro eléctrico: diciembre de 2026. '
		'https://www.enel.cl/content/dam/enel-cl/es/personas/informacion-de-utilidad/tarifas-y-reglamentos/tarifas/'
		'tarifas-reguladas/2026/Enel%20Distribuci%C3%B3n%20Chile%20SA._Tarifas%20Suministro%20El%C3%A9ctrico%208T_'
		'%20VAD%205T%20Diciembre%20de%202026.pdf'),
	'CGE DISTRIBUCIÓN': ('cge', 'CGE', 1065, FUENTE_SOLARPRO),
	'Chilquinta': ('chilquinta', 'Chilquinta', 1244.56,
		'Chilquinta Distribución S.A. (2026). Tarifas de suministro eléctrico: vigentes a contar del 1 de '
		'septiembre de 2026. https://a.storyblok.com/f/82872/x/bdb91a3794/suministro_chilquinta_202609.pdf'),
	'Casablanca': ('casablanca', 'Energía de Casablanca', 1233.92,
		'Empresa Eléctrica de Casablanca S.A. (2026). Tarifas de suministro eléctrico: vigentes a contar del 1 de '
		'septiembre de 2026. https://a.storyblok.com/f/271216/x/8e40c58170/suministro_edecsa_202609.pdf'),
	'Litoral': ('litoral', 'Compañía Eléctrica del Litoral', 2311.64,
		'Compañía Eléctrica del Litoral S.A. (2026). Tarifas de suministro eléctrico: vigentes a contar del 1 de '
		'septiembre de 2026. https://a.storyblok.com/f/188585/x/2c16eb2afb/suministro_litoral_202609.pdf'),
	'Saesa': ('saesa', 'Saesa', 1234, FUENTE_SOLARPRO),
	'Edelaysen': ('edelaysen', 'Edelaysen', 1306, FUENTE_SOLARPRO),
	# Sin fuente: estimación igual al cargo fijo de su grupo (CGE o Saesa).
	'CONAFE': ('conafe', 'CGE (ex Conafe)', 1065, None),
	'ELECDA': ('elecda', 'CGE (ex Elecda)', 1065, None),
	'ELIQSA': ('eliqsa', 'CGE (ex Eliqsa)', 1065, None),
	'EMELAT': ('emelat', 'CGE (ex Emelat)', 1065, None),
	'EMELARI': ('emelari', 'CGE (ex Emelari)', 1065, None),
	'Edelmag': ('edelmag', 'Edelmag', 1065, None),
	'Frontel': ('frontel', 'Frontel', 1234, None),
	'Luz Osorno': ('luz-osorno', 'Luz Osorno', 1234, None),
}
PRIORIDAD = ['enel', 'cge', 'chilquinta', 'conafe', 'elecda', 'eliqsa', 'emelat', 'emelari', 'saesa',
	'edelaysen', 'edelmag', 'frontel', 'luz-osorno', 'casablanca', 'litoral', 'cec']
AEREO = {'Aéreo', 'BT_AA'}

# Cooperativa Eléctrica Curicó: no está en la planilla; pliego oficial de diciembre de 2026, con IVA.
CEC = {'curico': 281.697, 'molina': 281.697, 'romeral': 272.484, 'teno': 266.597}
CEC_CARGO_FIJO = 4844.276

# Catálogo. Potencia y standby del Manual Estado Verde (MMA) cuando la fuente es FUENTE_MMA; las horas y
# días sugeridos son supuestos de uso típico que la persona ajusta. Las filas sin fuente son estimaciones:
# artefactos que el manual no incluye, y el refrigerador, cuyo valor del manual (600 W, "funcionamiento
# cíclico") no representa la potencia media: se usa 150 W durante 8 h/día (el compresor funciona cerca de
# un tercio del día), ≈ 36 kWh/mes.
CATALOGO = [
	# id, nombre, categoría, potencia W, standby W, horas/día, días/mes, fuente
	('refrigerador', 'Refrigerador', 'Cocina', 150, 0, 8, 30, None),
	('microondas', 'Microondas', 'Cocina', 2000, 10, 0.2, 20, FUENTE_MMA),
	('hervidor', 'Hervidor eléctrico', 'Cocina', 1800, 5, 0.2, 30, FUENTE_MMA),
	('horno-electrico', 'Horno eléctrico', 'Cocina', 1500, 10, 0.5, 8, FUENTE_MMA),
	('lavadora', 'Lavadora', 'Lavado', 500, 1, 1, 12, None),
	('plancha', 'Plancha', 'Lavado', 1200, 0, 0.5, 8, None),
	('televisor', 'Televisor', 'Entretención', 100, 15, 4, 30, FUENTE_MMA),
	('notebook', 'Computador portátil', 'Computación', 60, 1, 5, 22, None),
	('computador-escritorio', 'Computador con pantalla', 'Computación', 100, 15, 4, 22, FUENTE_MMA),
	('monitor', 'Monitor', 'Computación', 60, 10, 6, 22, FUENTE_MMA),
	('impresora', 'Impresora', 'Computación', 500, 8, 0.1, 8, FUENTE_MMA),
	('escaner', 'Escáner', 'Computación', 300, 3, 0.05, 4, FUENTE_MMA),
	('router', 'Router wifi', 'Comunicaciones', 10, 0, 24, 30, None),
	('telefono-inalambrico', 'Teléfono inalámbrico', 'Comunicaciones', 20, 5, 1, 30, FUENTE_MMA),
	('cargador', 'Cargador de celular', 'Comunicaciones', 5, 0.3, 2, 30, None),
	('ampolleta-led', 'Ampolleta LED', 'Iluminación', 7, 0, 5, 30, FUENTE_MMA),
	('ampolleta-eficiente', 'Ampolleta eficiente 11 W', 'Iluminación', 11, 0, 5, 30, FUENTE_MMA),
	('ampolleta-incandescente-60', 'Ampolleta incandescente 60 W', 'Iluminación', 60, 0, 5, 30, FUENTE_MMA),
	('ampolleta-incandescente-100', 'Ampolleta incandescente 100 W', 'Iluminación', 100, 0, 5, 30, FUENTE_MMA),
	('tubo-fluorescente', 'Tubo fluorescente', 'Iluminación', 40, 0, 5, 30, FUENTE_MMA),
	('estufa', 'Estufa eléctrica', 'Climatización', 1500, 10, 3, 30, FUENTE_MMA),
	('ventilador', 'Ventilador', 'Climatización', 90, 5, 4, 30, FUENTE_MMA),
	('secador', 'Secador de pelo', 'Cuidado personal', 1800, 0, 0.15, 30, None),
]


def slug(texto: str) -> str:
	t = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode().lower()
	return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def leer_planilla():
	"""Devuelve {comuna_id: {nombre, region, servicios: {dist_id: (precio con IVA, vigencia)}}}."""
	ws = openpyxl.load_workbook(XLSX, data_only=True).worksheets[0]
	variantes = {}
	for region, comuna, dist, neto, vigencia, _sector, red, _fuente in list(ws.iter_rows(values_only=True))[1:]:
		if dist not in DISTRIBUIDORAS:
			sys.exit(f'Distribuidora desconocida en la planilla: {dist}')
		variantes.setdefault((region, comuna, DISTRIBUIDORAS[dist][0]), []).append((red, float(neto), str(vigencia)[:10]))
	comunas = {}
	for (region, comuna, did), filas in variantes.items():
		aereas = [f for f in filas if f[0] in AEREO]
		# Una variante aérea por compañía y comuna; si no hay, la de menor precio (no se promedian variantes).
		red, neto, vigencia = min(aereas or filas, key=lambda f: f[1])
		c = comunas.setdefault(slug(comuna), {'nombre': comuna, 'region': region, 'servicios': {}})
		c['servicios'][did] = (round(neto * IVA, 3), vigencia)
	for cid, precio in CEC.items():
		comunas[cid]['servicios']['cec'] = (precio, '2026-12-01')
	return comunas


def sql_texto(v):
	return 'null' if v is None else "'" + str(v).replace("'", "''") + "'"


def generar():
	comunas = leer_planilla()
	dist = {did: (nombre, cargo, fuente) for did, nombre, cargo, fuente in DISTRIBUIDORAS.values()}
	dist['cec'] = ('Cooperativa Eléctrica Curicó (CEC)', CEC_CARGO_FIJO, FUENTE_CEC)
	precios = {did: [] for did in dist}
	for c in comunas.values():
		for did, (p, _) in c['servicios'].items():
			precios[did].append(p)
	# Tarifa base de cada compañía (solo se usa si una comuna no tiene precio propio): mediana de sus comunas.
	base = {did: round(statistics.median(ps), 3) for did, ps in precios.items()}
	orden = lambda c: sorted(c['servicios'], key=PRIORIDAD.index)

	# ---------- seed.sql ----------
	s = []
	s.append(f"""-- =============================================================================
-- EcoConsumo: datos de referencia. ARCHIVO GENERADO por supabase/generar_datos.py; no editar a mano.
--
-- {len(comunas)} comunas, {len(dist)} compañías y {len(CATALOGO)} artefactos. Precios con IVA (19 %), comparables con la boleta.
--   Precio del kWh: TarifasChile, red aérea BT1a, oct.-nov. 2026 (investigación de Bairon) × 1,19;
--     Curicó, Molina, Romeral y Teno con la CEC: pliego oficial de diciembre de 2026.
--   Cargo fijo: pliegos oficiales (Enel, Chilquinta, Casablanca, Litoral, CEC), SolarPro (CGE, Saesa,
--     Edelaysen) o, sin fuente, estimación igual al de su grupo (ex Conafe/Elecda/Eliqsa/Emelat/Emelari y
--     Edelmag → CGE; Frontel y Luz Osorno → Saesa).
--   Catálogo: Manual Estado Verde (MMA) y estimaciones (filas sin fuente).
--
-- Se puede ejecutar varias veces. Reemplaza las tarifas y el catálogo; actualiza comunas y compañías sin
-- borrar las que usen hogares ya guardados.
-- =============================================================================

begin;

insert into public.distribuidoras (id, nombre, precio_kwh, cargo_fijo, fuente) values""")
	s.append(',\n'.join(
		f"\t({sql_texto(did)}, {sql_texto(n)}, {base[did]}, {c}, {sql_texto(f)})"
		for did, (n, c, f) in sorted(dist.items(), key=lambda x: PRIORIDAD.index(x[0]))))
	s.append("""on conflict (id) do update set
	nombre = excluded.nombre, precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo,
	fuente = excluded.fuente, actualizado_en = now();

insert into public.comunas (id, nombre, region) values""")
	s.append(',\n'.join(f"\t({sql_texto(cid)}, {sql_texto(c['nombre'])}, {sql_texto(c['region'])})"
		for cid, c in sorted(comunas.items())))
	s.append("""on conflict (id) do update set
	nombre = excluded.nombre, region = excluded.region;

-- Una sola principal por comuna: se desmarcan todas y se marcan de nuevo.
update public.comuna_distribuidoras set principal = false where principal;

insert into public.comuna_distribuidoras (comuna_id, distribuidora_id, principal) values""")
	s.append(',\n'.join(f"\t({sql_texto(cid)}, {sql_texto(did)}, {'true' if i == 0 else 'false'})"
		for cid, c in sorted(comunas.items()) for i, did in enumerate(orden(c))))
	s.append("""on conflict (comuna_id, distribuidora_id) do update set principal = excluded.principal;

delete from public.tarifas;

insert into public.tarifas (comuna_id, distribuidora_id, precio_kwh, cargo_fijo, vigente_desde, fuente) values""")
	s.append(',\n'.join(
		f"\t({sql_texto(cid)}, {sql_texto(did)}, {p}, {dist[did][1]}, '{v}', "
		f"{sql_texto(FUENTE_CEC if did == 'cec' else FUENTE_TARIFASCHILE)})"
		for cid, c in sorted(comunas.items()) for did in orden(c) for p, v in [c['servicios'][did]]))
	s.append(""";

insert into public.catalogo_artefactos
	(id, nombre, categoria, potencia_w, standby_w, horas_dia_sugeridas, dias_mes_sugeridos, fuente) values""")
	s.append(',\n'.join(f"\t({sql_texto(i)}, {sql_texto(n)}, {sql_texto(cat)}, {p}, {st}, {h}, {d}, {sql_texto(f)})"
		for i, n, cat, p, st, h, d, f in CATALOGO))
	s.append(f"""on conflict (id) do update set
	nombre = excluded.nombre, categoria = excluded.categoria, potencia_w = excluded.potencia_w,
	standby_w = excluded.standby_w, horas_dia_sugeridas = excluded.horas_dia_sugeridas,
	dias_mes_sugeridos = excluded.dias_mes_sugeridos, fuente = excluded.fuente;

-- Artefactos del catálogo anterior que ya no están (los hogares guardados los conservan, sin vínculo).
delete from public.catalogo_artefactos where id not in ({', '.join(sql_texto(a[0]) for a in CATALOGO)});

commit;
""")
	SEED.write_text('\n'.join(s), encoding='utf-8', newline='\n')

	# ---------- ejemplo.ts ----------
	j = lambda v: json.dumps(v, ensure_ascii=False)
	fuentes = sorted({f for _, _, f in dist.values() if f} | {FUENTE_TARIFASCHILE, FUENTE_MMA})
	nombre_fuente = {f: f'F{i}' for i, f in enumerate(fuentes)}
	ref = lambda f: nombre_fuente[f] if f else 'undefined'
	t = ["""/**
 * Datos de referencia de respaldo: los mismos de `supabase/seed.sql`. Se usan si no hay base de datos
 * configurada o si Supabase no responde.
 *
 * ARCHIVO GENERADO por `supabase/generar_datos.py` a partir de la investigación de tarifas y del catálogo
 * (detalle de las fuentes y criterios en ese script). No editar a mano.
 */
import type { ArtefactoCatalogo, Comuna, Distribuidora } from './tipos';
"""]
	t += [f'const {nombre_fuente[f]} = {j(f)};' for f in fuentes]
	t.append(f'const FCEC = F{fuentes.index(FUENTE_CEC)};\n')
	t.append('export const distribuidoras: Distribuidora[] = [')
	for did, (n, c, f) in sorted(dist.items(), key=lambda x: PRIORIDAD.index(x[0])):
		t.append(f'\t{{ id: {j(did)}, nombre: {j(n)}, tarifaBase: {{ precioKwh: {base[did]}, cargoFijo: {c} }}, fuente: {ref(f)} }},')
	t.append('];\n')
	t.append('/** Compañía con su precio en la comuna; la primera de cada comuna es la principal. */')
	t.append('const s = (distribuidoraId: string, precioKwh: number, cargoFijo: number, fuente: string) => ')
	t.append('\t({ distribuidoraId, tarifa: { precioKwh, cargoFijo }, fuente });\n')
	t.append('export const comunas: Comuna[] = [')
	for cid, c in sorted(comunas.items()):
		serv = ', '.join(
			f"s({j(did)}, {c['servicios'][did][0]}, {dist[did][1]}, {'FCEC' if did == 'cec' else ref(FUENTE_TARIFASCHILE)})"
			for did in orden(c))
		t.append(f"\t{{ id: {j(cid)}, nombre: {j(c['nombre'])}, region: {j(c['region'])}, servicios: [{serv}] }},")
	t.append('];\n')
	t.append('export const catalogo: ArtefactoCatalogo[] = [')
	for i, n, cat, p, st, h, d, f in CATALOGO:
		t.append(f'\t{{ id: {j(i)}, nombre: {j(n)}, categoria: {j(cat)}, potenciaW: {p}, standbyW: {st}, '
			f'horasDiaSugeridas: {h}, diasMesSugeridos: {d}, fuente: {ref(f)} }},')
	t.append('];\n')
	EJEMPLO.write_text('\n'.join(t), encoding='utf-8', newline='\n')

	n_servicios = sum(1 for c in comunas.values() for _ in c['servicios'])
	print(f'{len(comunas)} comunas, {n_servicios} servicios, {len(dist)} compañías, {len(CATALOGO)} artefactos.')


if __name__ == '__main__':
	generar()
