-- =============================================================================
-- EcoConsumo: datos de EJEMPLO para desarrollo (los mismos de src/lib/datos/ejemplo.ts)
--
-- Los precios son ficticios y la asignación de comunas a distribuidoras debe verificarse.
-- La columna "fuente" queda vacía a propósito: la aplicación muestra el aviso de datos
-- provisorios mientras algún dato no tenga fuente. Se reemplazarán por la investigación de
-- tarifas (Bairon, bitácora fila 35) y el catálogo de artefactos (Bairon, fila 36).
--
-- Se puede ejecutar varias veces: actualiza las filas existentes.
-- =============================================================================

insert into public.distribuidoras (id, nombre, precio_kwh, cargo_fijo) values
	('enel',       'Enel Distribución', 200, 1000),
	('cge',        'CGE',               210, 1100),
	('chilquinta', 'Chilquinta',        205, 1050),
	('saesa',      'Saesa',             220, 1200)
on conflict (id) do update set
	nombre = excluded.nombre, precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo,
	actualizado_en = now();

insert into public.comunas (id, nombre, region) values
	('santiago',     'Santiago',     'Metropolitana'),
	('providencia',  'Providencia',  'Metropolitana'),
	('maipu',        'Maipú',        'Metropolitana'),
	('valparaiso',   'Valparaíso',   'Valparaíso'),
	('vina-del-mar', 'Viña del Mar', 'Valparaíso'),
	('rancagua',     'Rancagua',     'O''Higgins'),
	('talca',        'Talca',        'Maule'),
	('concepcion',   'Concepción',   'Biobío'),
	('temuco',       'Temuco',       'La Araucanía'),
	('osorno',       'Osorno',       'Los Lagos'),
	('puerto-montt', 'Puerto Montt', 'Los Lagos')
on conflict (id) do update set
	nombre = excluded.nombre, region = excluded.region;

-- Compañías que atienden cada comuna; la principal se selecciona automáticamente. Para agregar una
-- segunda compañía a una comuna, agregar otra fila con principal = false.
insert into public.comuna_distribuidoras (comuna_id, distribuidora_id, principal) values
	('santiago',     'enel',       true),
	('providencia',  'enel',       true),
	('maipu',        'enel',       true),
	('valparaiso',   'chilquinta', true),
	('vina-del-mar', 'chilquinta', true),
	('rancagua',     'cge',        true),
	('talca',        'cge',        true),
	('concepcion',   'cge',        true),
	('temuco',       'cge',        true),
	('osorno',       'saesa',      true),
	('puerto-montt', 'saesa',      true)
on conflict (comuna_id, distribuidora_id) do update set principal = excluded.principal;

insert into public.tarifas (comuna_id, distribuidora_id, precio_kwh, cargo_fijo, vigente_desde) values
	('providencia',  'enel',       198, 1000, '2026-11-01'),
	('vina-del-mar', 'chilquinta', 207, 1050, '2026-11-01'),
	('concepcion',   'cge',        215, 1100, '2026-11-01')
on conflict (comuna_id, distribuidora_id, vigente_desde) do update set
	precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo;

-- -----------------------------------------------------------------------------
-- Curicó, Molina, Romeral y Teno (Maule): datos investigados el 03-12-2026
--
-- Cada comuna es atendida por dos compañías; la de cada hogar depende de su dirección y aparece en
-- la boleta:
--   CGE (principal): zonas urbanas. Precio neto de la energía BT1a, red aérea, desde el 01-10-2026,
--     según TarifasChile (EcoConsumo_Tarifas.xlsx, Bairon); con IVA (19 %):
--       Curicó  (STxE-1-A) 214,645  · 1,19 = 255,428 $/kWh
--       Molina  (STxE-6-A) 214,645  · 1,19 = 255,428 $/kWh
--       Romeral (STxE-1-A) 207,587  · 1,19 = 247,029 $/kWh
--       Teno    (STxE-1-A) 203,0761 · 1,19 = 241,661 $/kWh
--     El cargo fijo no se pudo obtener (el sitio de CGE no permite la consulta automatizada): queda
--     el de la tarifa base, provisorio, y por eso estas filas no tienen fuente.
--   CEC, Cooperativa de Abastecimiento de Energía Eléctrica Curicó Ltda.: atiende sectores de
--     Curicó, Molina, Romeral, Teno y Chimbarongo. Tarifa BT1a vigente desde el 01-12-2026, valores
--     con IVA:
--       cargo fijo mensual (igual en las cuatro comunas)     4.844,276 $/mes
--       transmisión 31,512 + energía E + compras de potencia 34,485
--       + potencia base de distribución 43,853 + servicio público 0,911 (tramo hasta 350 kWh,
--       exento de IVA) = 110,761 + E $/kWh, donde el cargo por energía E depende de la comuna:
--       Curicó y Molina E = 170,936 → 281,697 $/kWh
--       Romeral         E = 161,723 → 272,484 $/kWh
--       Teno            E = 155,836 → 266,597 $/kWh
-- Los precios se guardan con IVA, para que el costo estimado sea comparable con la boleta.
-- -----------------------------------------------------------------------------

insert into public.distribuidoras (id, nombre, precio_kwh, cargo_fijo, fuente) values
	('cec', 'Cooperativa Eléctrica Curicó (CEC)', 281.697, 4844.276,
		'Cooperativa de Abastecimiento de Energía Eléctrica Curicó Ltda. (2026). Tarifa de suministro eléctrico: vigente a contar del 1 de diciembre de 2026. https://www.cecltda.cl/archivos/tarifas/202612/v1.pdf')
on conflict (id) do update set
	nombre = excluded.nombre, precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo,
	fuente = excluded.fuente, actualizado_en = now();

insert into public.comunas (id, nombre, region) values
	('curico',  'Curicó',  'Maule'),
	('molina',  'Molina',  'Maule'),
	('romeral', 'Romeral', 'Maule'),
	('teno',    'Teno',    'Maule')
on conflict (id) do update set
	nombre = excluded.nombre, region = excluded.region;

insert into public.comuna_distribuidoras (comuna_id, distribuidora_id, principal) values
	('curico',  'cge', true),
	('curico',  'cec', false),
	('molina',  'cge', true),
	('molina',  'cec', false),
	('romeral', 'cge', true),
	('romeral', 'cec', false),
	('teno',    'cge', true),
	('teno',    'cec', false)
on conflict (comuna_id, distribuidora_id) do update set principal = excluded.principal;

-- CGE: cargo fijo provisorio (el de su tarifa base), sin fuente hasta confirmarlo.
insert into public.tarifas (comuna_id, distribuidora_id, precio_kwh, cargo_fijo, vigente_desde, fuente) values
	('curico',  'cge', 255.428, 1100, '2026-10-01', null),
	('molina',  'cge', 255.428, 1100, '2026-10-01', null),
	('romeral', 'cge', 247.029, 1100, '2026-10-01', null),
	('teno',    'cge', 241.661, 1100, '2026-10-01', null)
on conflict (comuna_id, distribuidora_id, vigente_desde) do update set
	precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo, fuente = excluded.fuente;

-- CEC: todas con la misma fuente.
insert into public.tarifas (comuna_id, distribuidora_id, precio_kwh, cargo_fijo, vigente_desde, fuente)
select c.comuna_id, 'cec', c.precio_kwh, 4844.276, '2026-12-01',
	'Cooperativa de Abastecimiento de Energía Eléctrica Curicó Ltda. (2026). Tarifa de suministro eléctrico: vigente a contar del 1 de diciembre de 2026. https://www.cecltda.cl/archivos/tarifas/202612/v1.pdf'
from (values
	('curico',  281.697),
	('molina',  281.697),
	('romeral', 272.484),
	('teno',    266.597)
) as c (comuna_id, precio_kwh)
on conflict (comuna_id, distribuidora_id, vigente_desde) do update set
	precio_kwh = excluded.precio_kwh, cargo_fijo = excluded.cargo_fijo, fuente = excluded.fuente;

insert into public.catalogo_artefactos
	(id, nombre, categoria, potencia_w, standby_w, horas_dia_sugeridas, dias_mes_sugeridos) values
	('refrigerador',  'Refrigerador',        'Cocina',           150,  0,    24,   30),
	('microondas',    'Microondas',          'Cocina',           1200, 2,    0.25, 20),
	('hervidor',      'Hervidor eléctrico',  'Cocina',           2000, 0,    0.2,  30),
	('lavadora',      'Lavadora',            'Lavado',           500,  1,    1,    12),
	('plancha',       'Plancha',             'Lavado',           1200, 0,    0.5,  8),
	('televisor',     'Televisor LED',       'Entretención',     100,  1,    4,    30),
	('notebook',      'Computador portátil', 'Entretención',     60,   1,    5,    22),
	('router',        'Router wifi',         'Entretención',     10,   0,    24,   30),
	('cargador',      'Cargador de celular', 'Entretención',     5,    0.3,  2,    30),
	('ampolleta-led', 'Ampolleta LED',       'Iluminación',      9,    0,    5,    30),
	('estufa',        'Estufa eléctrica',    'Climatización',    2000, 0,    3,    30),
	('secador',       'Secador de pelo',     'Cuidado personal', 1800, 0,    0.15, 30)
on conflict (id) do update set
	nombre = excluded.nombre, categoria = excluded.categoria, potencia_w = excluded.potencia_w,
	standby_w = excluded.standby_w, horas_dia_sugeridas = excluded.horas_dia_sugeridas,
	dias_mes_sugeridos = excluded.dias_mes_sugeridos;
