import csv
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from check_colisiones_n2 import (CLAVE, cargar_identidades, colisiones,
                                exigir_sin_colisiones)
from normalizar_indicador import cargar, canonico_informe, canonico


def fila(n, **changes):
    r = dict(fila=str(n), id_registro=f'N2-{n:06}', estado_fila='ok', duplicado_de='',
             id_informe='CONS_2026_09_NAC', id_indicador='GESTION_NAC_APROBACION',
             categoria_respuesta='Aprueba', dirigente_actor='Javier Milei',
             escenario_electoral='', jurisdiccion='Nacional', universo='16–75 años',
             anio='2026', mes='9', archivo_fuente_file_id='file')
    r.update(changes)
    return r


def guardar(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
        w.writeheader()
        w.writerows(rows)


class ColisionesN2(unittest.TestCase):
    def test_misma_clave_sin_elegir_principal_ni_valor(self):
        self.assertEqual(colisiones([fila(2, resultado='36.6'), fila(3, resultado='42')]), [['2', '3']])
        self.assertEqual(colisiones([fila(2, resultado='36.6'), fila(3, resultado='36.6')]), [['2', '3']])

    def test_excluir_confirmado_y_posible_solo_del_control_ok(self):
        self.assertEqual(colisiones([fila(2), fila(3, estado_fila='duplicado_confirmado', duplicado_de='N2-000002'),
                                     fila(4, estado_fila='posible_duplicado', duplicado_de='N2-000002')]), [])

    def test_clave_respeta_dimensiones(self):
        for campo in CLAVE:
            self.assertEqual(colisiones([fila(2), fila(3, **{campo: 'distinto'})]), [], campo)
        self.assertEqual(colisiones([fila(2), fila(3, categoria_respuesta='  APRUEBA ')]), [['2', '3']])

    def test_periodos_distintos_no_colisionan_y_mismo_periodo_si(self):
        ident = 'DALESSIOIROLBERENSZTEIN_2026_08_NAC_1000DIAS'
        rows = [fila(n, id_informe=ident, id_indicador='IMG_MILEI_NEGATIVA', mes=str(m))
                for n,m in [(2,5),(3,6),(4,7)]]
        self.assertEqual(colisiones(rows), [])
        rows[1]['mes'] = '05'
        self.assertEqual(colisiones(rows), [['2','3']])
        rows[1]['anio'] = '2025'
        self.assertEqual(colisiones(rows), [])
        self.assertEqual(colisiones([fila(2, mes=''), fila(3, mes='')]), [['2','3']])

    def test_periodo_retrospectivo_en_validador_de_serie(self):
        from validar_lote_opinion import periodo_observado
        d = cargar(); ident = 'DALESSIOIROLBERENSZTEIN_2026_08_NAC_1000DIAS'
        r = dict(fila='1551', id_informe_canonico=ident, mes='5', id_indicador='IMG_MILEI_NEGATIVA',
                 archivo_fuente_file_id=d['documentos_retrospectivos_acreditados'][ident]['archivo_fuente_file_id'])
        self.assertEqual(periodo_observado(r,d),5)
        with self.assertRaises(ValueError): periodo_observado(dict(r,mes='4'),d)
        with self.assertRaises(ValueError): periodo_observado(dict(r,archivo_fuente_file_id='otro'),d)

    def test_gate_y_conciliacion_estados(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'n2.tsv'; estado = Path(d) / 'estado.tsv'
            rows = [fila(2), fila(3, jurisdiccion='PBA')]; guardar(path, rows); guardar(estado, rows)
            self.assertEqual(exigir_sin_colisiones(path, estado), 2)
            guardar(path, [fila(2), fila(3)])
            with self.assertRaisesRegex(ValueError, 'claves repetidas'): exigir_sin_colisiones(path, estado)
            guardar(path, [fila(2), fila(3, estado_fila='duplicado_confirmado', duplicado_de='N2-000002')])
            with self.assertRaisesRegex(ValueError, 'divergen'): exigir_sin_colisiones(path, estado)
            with self.assertRaises(OSError): exigir_sin_colisiones(path.with_name('ausente.tsv'), estado)

    def test_falla_si_extracto_incompleto(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'n2.tsv'; guardar(path, [fila(2), fila(4)])
            with self.assertRaisesRegex(ValueError, 'no cubren'): cargar_identidades(path)

    def test_contrato_clave_y_cierre_completo(self):
        from estado_n2 import EstadoN2
        self.assertEqual(tuple(cargar()['control_colisiones_n2']['clave']), CLAVE)
        ident = cargar_identidades()
        self.assertEqual(colisiones(ident), [])
        est = EstadoN2.cargar()
        for f in range(2329,2335):
            r = est.estado(f)
            self.assertEqual(r['estado_fila'], 'posible_duplicado')
            self.assertEqual(r['duplicado_de'], f'N2-{f+158:06}')
            with self.assertRaises(ValueError): est.exigir_publicable(f)

    def test_qmonitor_usa_periodo_nominal_y_excluye_posibles(self):
        from estado_n2 import EstadoN2
        from qmonitor_economia import construir_qmonitor
        spec = json.loads((ROOT/'data/radar_mapping.json').read_text())['qmonitor_economia']
        ident = {r['fila']:r for r in cargar_identidades()}
        est = EstadoN2.cargar()
        with (ROOT/'data/bases/nivel2_extracto_radar.tsv').open() as f:
            n2 = {r['fila']:r for r in csv.DictReader(f,delimiter='\t')}
        def publicable(f):
            est.exigir_publicable(f)
            return n2[f]
        x = construir_qmonitor(spec, publicable, ident)
        serie=x['serie']
        self.assertEqual(serie['meses'], ['Oct-25','Nov-25','Dic-25†','Ene-26*','Feb-26','Mar-26',
                                          'Abr-26','May-26','Jun-26','Jul-26','Ago-26','Sep-26','Oct-26','Nov-26'])
        self.assertEqual(serie['pos'], [25,28,30,42,31,25,19,19,18,13,11,9,13,17])
        self.assertEqual(serie['neg'], [50,47,43,44,37,36,48,46,41,45,45,48,50,51])
        self.assertEqual(serie['estado_periodo'][2:5], ['difusion_reserva','excepcion','acreditado'])
        self.assertEqual(serie['fuente_periodo'][8], 'secundaria')
        self.assertEqual(serie['estado_periodo'].count('excepcion'), 1)
        ids={f for grupo in x['pregunta']['filas'] for f in grupo['filas']}
        self.assertEqual(len(ids),28)
        self.assertFalse(ids & set(range(2329,2335)))
        self.assertEqual({n['fila'] for n in x['notas']}, set(range(2319,2329)) | {2702,2703})
        self.assertTrue(all('https://' in n['rotulo'] and 'MEDIA' in n['rotulo'] for n in x['notas']))
        excluido=copy.deepcopy(spec)
        excluido['grupos'][0]['pos'].append(2329)
        with self.assertRaisesRegex(ValueError,'posible_duplicado'):
            construir_qmonitor(excluido, publicable, ident)
        sin_marca=copy.deepcopy(spec)
        next(g for g in sin_marca['grupos'] if 2325 in g['pos'])['periodo']='acreditado'
        with self.assertRaisesRegex(ValueError,'enero 2026 no acredita'):
            construir_qmonitor(sin_marca, publicable, ident)
        sin_url=copy.deepcopy(spec)
        del sin_url['grupos'][0]['url']
        with self.assertRaisesRegex(ValueError,'sin respaldo'):
            construir_qmonitor(sin_url, publicable, ident)

    def test_diccionario_coincide_con_la_grafia_de_drive(self):
        d = cargar()
        self.assertEqual(len(d['familias_id_informe']), 13)
        for orig, expect in [('ESPOP','UDESAESPOP'), ('ATLASINT','ATLASINTEL'),
                             ('ATLASINTEL_BLOOMBERG','ATLASINTEL'), ('MANAGEMENTFIT','MANAGFIT'),
                             ('ISASI_BURDMAN','ISASIBURDMAN')]:
            self.assertEqual(canonico_informe(orig+'_2026_10_NAC', d), expect+'_2026_10_NAC')
        for id_ in ['DALESSIOIROLBERENSZTEIN_2026_08_NAC_1000DIAS','PROYECCION_2026_09_NAC_COMUNICACIONGOBLOCAL',
                    'PULSORESEARCH_2026_10_NAC_FUTBOL','QSOCIAL_2026_11_NAC','QMONITOR_2026_11_NAC',
                    'PULSOCONSUMO_2026_10_NAC','PROYECCION_2026_07_NAC_EMBEBIDO','MYFCONSULTORA_2026_09_NAC']:
            self.assertEqual(canonico_informe(id_, d), id_)
        for suf, nombre in [('UDESA','ESPOP (UdeSA)'), ('GIACOBBE','Giacobbe & Asociados')]:
            for cat in ['POSITIVA','NEGATIVA','REGULAR','NS']:
                self.assertEqual(canonico(f'IMG_MILEI_{cat}_{suf}', d, [nombre])[0], f'IMG_MILEI_{cat}')
        self.assertEqual(canonico('IMG_MILEI_POSITIVA_UDESA', d, ['Giacobbe'])[0], 'IMG_MILEI_POSITIVA_UDESA')


if __name__ == '__main__':
    unittest.main()
