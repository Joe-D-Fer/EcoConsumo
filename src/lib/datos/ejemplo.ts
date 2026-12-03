/**
 * DATOS DE EJEMPLO, solo para desarrollo.
 *
 * Los precios son valores ficticios y la asignación de comunas a distribuidoras debe verificarse.
 * Se usan cuando no hay base de datos configurada; los mismos datos están en `supabase/seed.sql`.
 * Se reemplazarán por la investigación de tarifas (Bairon, bitácora fila 35) y por el catálogo de
 * artefactos (Bairon, fila 36) cuando se carguen en Supabase.
 */
import type { ArtefactoCatalogo, Comuna, Distribuidora } from './tipos';

const FUENTE_CEC =
	'Cooperativa de Abastecimiento de Energía Eléctrica Curicó Ltda. (2026). Tarifa de suministro eléctrico: ' +
	'vigente a contar del 1 de diciembre de 2026. https://www.cecltda.cl/archivos/tarifas/202612/v1.pdf';

/** Comuna del Maule atendida por CGE (principal) y por la Cooperativa Eléctrica Curicó. */
function comunaCgeCec(id: string, nombre: string, precioCge: number, precioCec: number): Comuna {
	return {
		id,
		nombre,
		region: 'Maule',
		servicios: [
			{ distribuidoraId: 'cge', tarifa: { precioKwh: precioCge, cargoFijo: 1100 } },
			{ distribuidoraId: 'cec', tarifa: { precioKwh: precioCec, cargoFijo: 4844.276 }, fuente: FUENTE_CEC }
		]
	};
}

export const distribuidoras: Distribuidora[] = [
	{ id: 'enel', nombre: 'Enel Distribución', tarifaBase: { precioKwh: 200, cargoFijo: 1000 } },
	{ id: 'cge', nombre: 'CGE', tarifaBase: { precioKwh: 210, cargoFijo: 1100 } },
	{ id: 'chilquinta', nombre: 'Chilquinta', tarifaBase: { precioKwh: 205, cargoFijo: 1050 } },
	{ id: 'saesa', nombre: 'Saesa', tarifaBase: { precioKwh: 220, cargoFijo: 1200 } },
	{
		id: 'cec',
		nombre: 'Cooperativa Eléctrica Curicó (CEC)',
		tarifaBase: { precioKwh: 281.697, cargoFijo: 4844.276 },
		fuente: FUENTE_CEC
	}
];

export const comunas: Comuna[] = [
	{ id: 'santiago', nombre: 'Santiago', region: 'Metropolitana', servicios: [{ distribuidoraId: 'enel' }] },
	{
		id: 'providencia',
		nombre: 'Providencia',
		region: 'Metropolitana',
		servicios: [{ distribuidoraId: 'enel', tarifa: { precioKwh: 198, cargoFijo: 1000 } }]
	},
	{ id: 'maipu', nombre: 'Maipú', region: 'Metropolitana', servicios: [{ distribuidoraId: 'enel' }] },
	{ id: 'valparaiso', nombre: 'Valparaíso', region: 'Valparaíso', servicios: [{ distribuidoraId: 'chilquinta' }] },
	{
		id: 'vina-del-mar',
		nombre: 'Viña del Mar',
		region: 'Valparaíso',
		servicios: [{ distribuidoraId: 'chilquinta', tarifa: { precioKwh: 207, cargoFijo: 1050 } }]
	},
	{ id: 'rancagua', nombre: 'Rancagua', region: "O'Higgins", servicios: [{ distribuidoraId: 'cge' }] },
	{ id: 'talca', nombre: 'Talca', region: 'Maule', servicios: [{ distribuidoraId: 'cge' }] },
	// Datos investigados el 03-12-2026 (detalle en supabase/seed.sql). Precios con IVA.
	// CGE: precio de TarifasChile con IVA; cargo fijo provisorio, por eso no tiene fuente.
	comunaCgeCec('curico', 'Curicó', 255.428, 281.697),
	comunaCgeCec('molina', 'Molina', 255.428, 281.697),
	comunaCgeCec('romeral', 'Romeral', 247.029, 272.484),
	comunaCgeCec('teno', 'Teno', 241.661, 266.597),
	{
		id: 'concepcion',
		nombre: 'Concepción',
		region: 'Biobío',
		servicios: [{ distribuidoraId: 'cge', tarifa: { precioKwh: 215, cargoFijo: 1100 } }]
	},
	{ id: 'temuco', nombre: 'Temuco', region: 'La Araucanía', servicios: [{ distribuidoraId: 'cge' }] },
	{ id: 'osorno', nombre: 'Osorno', region: 'Los Lagos', servicios: [{ distribuidoraId: 'saesa' }] },
	{ id: 'puerto-montt', nombre: 'Puerto Montt', region: 'Los Lagos', servicios: [{ distribuidoraId: 'saesa' }] }
];

export const catalogo: ArtefactoCatalogo[] = [
	{ id: 'refrigerador', nombre: 'Refrigerador', categoria: 'Cocina', potenciaW: 150, standbyW: 0, horasDiaSugeridas: 24, diasMesSugeridos: 30 },
	{ id: 'microondas', nombre: 'Microondas', categoria: 'Cocina', potenciaW: 1200, standbyW: 2, horasDiaSugeridas: 0.25, diasMesSugeridos: 20 },
	{ id: 'hervidor', nombre: 'Hervidor eléctrico', categoria: 'Cocina', potenciaW: 2000, standbyW: 0, horasDiaSugeridas: 0.2, diasMesSugeridos: 30 },
	{ id: 'lavadora', nombre: 'Lavadora', categoria: 'Lavado', potenciaW: 500, standbyW: 1, horasDiaSugeridas: 1, diasMesSugeridos: 12 },
	{ id: 'plancha', nombre: 'Plancha', categoria: 'Lavado', potenciaW: 1200, standbyW: 0, horasDiaSugeridas: 0.5, diasMesSugeridos: 8 },
	{ id: 'televisor', nombre: 'Televisor LED', categoria: 'Entretención', potenciaW: 100, standbyW: 1, horasDiaSugeridas: 4, diasMesSugeridos: 30 },
	{ id: 'notebook', nombre: 'Computador portátil', categoria: 'Entretención', potenciaW: 60, standbyW: 1, horasDiaSugeridas: 5, diasMesSugeridos: 22 },
	{ id: 'router', nombre: 'Router wifi', categoria: 'Entretención', potenciaW: 10, standbyW: 0, horasDiaSugeridas: 24, diasMesSugeridos: 30 },
	{ id: 'cargador', nombre: 'Cargador de celular', categoria: 'Entretención', potenciaW: 5, standbyW: 0.3, horasDiaSugeridas: 2, diasMesSugeridos: 30 },
	{ id: 'ampolleta-led', nombre: 'Ampolleta LED', categoria: 'Iluminación', potenciaW: 9, standbyW: 0, horasDiaSugeridas: 5, diasMesSugeridos: 30 },
	{ id: 'estufa', nombre: 'Estufa eléctrica', categoria: 'Climatización', potenciaW: 2000, standbyW: 0, horasDiaSugeridas: 3, diasMesSugeridos: 30 },
	{ id: 'secador', nombre: 'Secador de pelo', categoria: 'Cuidado personal', potenciaW: 1800, standbyW: 0, horasDiaSugeridas: 0.15, diasMesSugeridos: 30 }
];
