import csv, json, subprocess, sys, unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RadarDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = json.loads((ROOT / 'data/radar_data.json').read_text(encoding='utf-8'))
        with open(ROOT / 'data/radar_trazabilidad.csv', encoding='utf-8') as f:
            cls.T = list(csv.DictReader(f))

    def test_json_regenerado_desde_bases(self):
        r = subprocess.run([sys.executable, 'scripts/build_radar_data.py', '--check'], cwd=ROOT)
        self.assertEqual(r.returncode, 0, 'radar_data.json no coincide con lo que generan las bases')

    def test_icg_octubre_una_sola_vez(self):
        filas = [t for t in self.T if t['ruta'] == 'ICG' and t['mes'] == 'Oct-26']
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]['fila'], '1086')
        self.assertEqual(self.D['ICG'][self.D['MESI'].index('Oct-26')], 1.95)

    def test_isasi_agosto_corregido(self):
        i = self.D['MG'].index('Ago-26')
        self.assertEqual(self.D['GESTION']['Isasi']['aprob'][i], 42)
        self.assertEqual(self.D['GESTION']['Isasi']['desaprob'][i], 48)

    def test_valores_oct_nov_trazados(self):
        trazados = {(t['ruta'], t['mes']) for t in self.T if t['estado'] != 'retirado'}
        for grupo, eje, campos in (('IMG', 'MI', ('pos', 'neg')), ('GESTION', 'MG', ('aprob', 'desaprob')), ('CONS', 'MV', ('lla', 'pj'))):
            for nombre, s in self.D[grupo].items():
                for c in campos:
                    for mes in ('Oct-26', 'Nov-26'):
                        v = s.get(c, [None] * 20)[self.D[eje].index(mes)]
                        if v is not None:
                            self.assertIn((f'{grupo}.{nombre}.{c}', mes), trazados, f'{grupo}.{nombre}.{c} {mes} sin fuente')

    def test_proximos_no_incluye_datos_ya_cargados(self):
        """Una publicación con valor en su serie no puede figurar como «próxima»."""
        series = {'ICG': ('ICG', 'MESI'), 'ICC': ('ICC', 'MESI'),
                  'IPC Nación': ('IPC', 'MIPC'), 'IPCBA CABA': ('IPCBA_FULL', 'MINFL')}
        for c in self.D['ENCABEZADO']['proximos']:
            if c['modulo'] in series:
                serie, eje = series[c['modulo']]
                if c['mes'] not in self.D[eje]:
                    continue  # el eje aún no llega a ese mes: no hay dato posible
                i = self.D[eje].index(c['mes'])
                v = self.D[serie][i] if i < len(self.D[serie]) else None
                self.assertIsNone(v, f"{c['nombre']} {c['mes']} está en «próximos» pero ya tiene dato ({v})")

    def test_noviembre_parcial_presente(self):
        for eje in ('MESI', 'MI', 'MG', 'MV'):
            self.assertEqual(self.D[eje][-1], 'Dic-26' if eje in ('MI', 'MG') else 'Nov-26')
        corte = self.D['META']['corte']
        fecha = date.fromisoformat(corte['fecha'])
        self.assertIn(f'corte al {fecha:%d/%m/%Y}', corte['etiqueta'])
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('id="corteGeneral"', html)
        self.assertIn('META.corte.fecha', html)

    def test_html_no_trae_valores_embebidos(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn("fetch('./data/radar_data.json'", html)
        self.assertNotIn('const IMG=', html)
        self.assertNotIn('const GESTION=', html)

    def test_tarjetas_oficiales_dinamicas(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        for node in ('kpiIPC','kpiIPCBA','fuenteIPC','fuenteIPCacum','fuenteIPCBAacum','corteGeneral','cortePie'):
            self.assertIn('id="'+node+'"', html)
        self.assertIn('renderOficiales();', html)
        self.assertNotIn('Acum. ene-oct 2026: 26,3%', html)
        for t in self.D['ENCABEZADO']['publicados']:
            if t.get('serie') in ('IPC','IPCBA_FULL','ICC','ICG'):
                i=self.D[t['eje']].index(next(m for m in self.D[t['eje']] if m.lower()==t['periodo']))
                self.assertEqual(t['valor'],self.D[t['serie']][i])

    def test_cp_nota_en_fuentes_y_metodologia(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(html.count('C-P Consultora es una consultora económica; informe propio sobre series oficiales de empleo e ingresos'), 2)
        self.assertIn('id="fuentesCp"', html)
        self.assertIn('id="metodoCp"', html)
        self.assertNotIn('notaCp(', html)

    def test_economia_percibida_nota_desplegable(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn("['Economía percibida · series por consultora','Expectativas · series por consultora','Agenda pública · problema principal por consultora','Intención de voto · series por consultora (no se promedian entre consultoras)'].includes(g.titulo)", html)
        self.assertIn('<summary>Ver fuentes y notas del gráfico</summary>', html)

    def test_notas_imagen_horizontales(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('#tab-imagen .notas-horizontales{display:flex;flex-wrap:wrap',html)
        self.assertIn("group.className='notas-horizontales'",html)
        for label in ('Nota CELAG','Nota de lectura','Nota sobre huecos'):
            self.assertIn('data-nota-titulo="'+label+'"',html)

    def test_nota_origen_semaforo_desplegable(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('id="notaOrigenSemaforo"',html)
        self.assertIn('<summary>Ver fuentes y notas del semáforo</summary>',html)
        self.assertIn('Semáforo generado desde data/radar_data.json:',html)

    def test_nota_qmonitor_balotaje_desplegable(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn("const qmonitorBalotaje=g.titulo==='QMonitor · balotaje Milei–Kicillof'",html)
        self.assertIn('<summary>Ver notas de evolución de QMonitor</summary>',html)
        self.assertIn("qmonitorBalotaje?'':",html)


class NormalizacionIndicadoresTests(unittest.TestCase):
    """El control que impide fusionar series distintas tiene que seguir fallando.

    Un diccionario de normalización mal escrito une dos indicadores que no son la
    misma pregunta y apila dos series en una línea, sin avisar. Pasó con ICC_CIF y
    sus subíndices regionales _CABA, _GBA e _INTERIOR. El control que lo detecta
    vale sólo si no se puede debilitar sin que algo falle: este test debilita la
    regla a propósito y exige que el control corte.
    """

    def test_check_pasa_con_las_reglas_vigentes(self):
        r = subprocess.run([sys.executable, 'scripts/check_indicadores.py'],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_fusionar_series_distintas_corta_la_corrida(self):
        import shutil, tempfile
        dicc = ROOT / 'data/diccionario_indicadores.json'
        norm = ROOT / 'scripts/normalizar_indicador.py'
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(dicc, Path(tmp) / 'd'); shutil.copy(norm, Path(tmp) / 'n')
            try:
                d = json.loads(dicc.read_text(encoding='utf-8'))
                d['excepciones'] = [x for x in d['excepciones'] if not x.startswith('ICC_CIF_')]
                dicc.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n',
                                encoding='utf-8')
                t = norm.read_text(encoding='utf-8')
                t = t.replace("cons = set(dicc['consultoras'])",
                              "cons = set(dicc['consultoras']) | set(dicc['territorios'])")
                t = t.replace("        if consultoras_fila is not None and not confirma(",
                              "        if partes[-1] in set(dicc['territorios']):\n"
                              "            pass\n"
                              "        elif consultoras_fila is not None and not confirma(")
                norm.write_text(t, encoding='utf-8')
                r = subprocess.run([sys.executable, 'scripts/check_indicadores.py'],
                                   cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(r.returncode, 1,
                                 'el control dejó pasar una fusión de series distintas')
                self.assertIn('ICC_CIF', r.stderr)
                self.assertIn('llevan datos distintos', r.stderr)
            finally:
                shutil.copy(Path(tmp) / 'd', dicc); shutil.copy(Path(tmp) / 'n', norm)


if __name__ == '__main__':
    unittest.main()


def test_fuente_secundaria_rotulada():
    """Parte XVI: todo valor de fuente secundaria llega con rótulo y separado en UPD."""
    import json
    from pathlib import Path
    d = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'radar_data.json').read_text())
    sec = [it for t in d['UPD'].values() for its in t.values() for it in its if it.get('secundaria')]
    assert sec, 'se esperaba al menos el IPC sep-26 de monitorargy'
    for it in sec:
        assert it['secundaria'].startswith('FUENTE SECUNDARIA · ')
        assert 'consultado 2026-' in it['secundaria'] and 'fuente original:' in it['secundaria']


class LoteOpinion17DicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = json.loads((ROOT/'data/radar_data.json').read_text())
        cls.M = json.loads((ROOT/'data/radar_mapping.json').read_text())
        with (ROOT/'data/radar_trazabilidad.csv').open(encoding='utf-8') as f:
            cls.T = list(csv.DictReader(f))
        with (ROOT/'data/bases/lote_opinion_2026-12-17.tsv').open(encoding='utf-8') as f:
            cls.A = {r['fila']:r for r in csv.DictReader(f,delimiter='\t')}
    def test_nuevas_olas_y_trazabilidad(self):
        for grupo, eje, nombre, campo, mes, valor, fila in (
            ('IMG','MI','Proyección','pos','Dic-26',37.8,2661),
            ('IMG','MI','Proyección','neg','Dic-26',57.5,2662),
            ('GESTION','MG','Proyección','aprob','Dic-26',37.4,2657),
            ('GESTION','MG','Proyección','desaprob','Dic-26',57.2,2658),
            ('IMG','MI','ESPOP','pos','Dic-26',34,2663),
            ('IMG','MI','ESPOP','neg','Dic-26',60,2664),
            ('GESTION','MG','ESPOP','aprob','Dic-26',35,2665),
            ('GESTION','MG','ESPOP','desaprob','Dic-26',61,2666),
            ('GESTION','MG','Isasi','aprob','Sep-26',43,2653),
            ('GESTION','MG','Isasi','desaprob','Sep-26',49,2659),
        ):
            self.assertEqual(self.D[grupo][nombre][campo][self.D[eje].index(mes)],valor)
            t=[t for t in self.T if t['ruta']==f'{grupo}.{nombre}.{campo}' and t['mes']==mes]
            self.assertEqual([x['fila'] for x in t],[str(fila)])
    def test_duplicado_y_cortes_no_elegibles(self):
        self.assertFalse(any(t['fila']=='2478' for t in self.T))
        self.assertTrue(any(t['fila']=='2525' and t['ruta']=='GESTION.Proyección.aprob' for t in self.T))
        for t in self.T:
            self.assertNotIn(t['fila'],list(map(str,range(2667,2676))))
        self.assertFalse(any(p['fila_img']==2478 or p['fila_ges']==2478 for p in self.D['PARES']['pares']))
        self.assertFalse(any(p['cons']=='Isasi-Burdman' and p['mes']=='Sep-26' for p in self.D['PARES']['pares']))
        self.assertFalse(any(p['cons']=='ESPOP (UdeSA)' and p['mes']=='Nov-26' for p in self.D['PARES']['pares']))
        self.assertFalse(any(p['cons']=='Haime' for p in self.D['PARES']['pares']))
    def test_secundarias_y_salvedades(self):
        for fila in (2653,2659,2657,2658,2661,2662,2526,2527,2528,2529):
            self.assertEqual(self.A[str(fila)]['comparabilidad'],'MEDIA')
            self.assertTrue(any(str(t['fila'])==str(fila) and t['rotulo'].startswith('FUENTE SECUNDARIA · ') for t in self.D['SECUNDARIA']))
        self.assertFalse(any(t['fila'] in ['2660','2676','2677'] for t in self.T))
        for p in self.D['PARES']['pares']:
            if p['cons']=='Proyección' and p['mes']=='Dic-26':
                self.assertAlmostEqual(p['gap'],p['gestion']-p['imagen'],places=1)
        self.assertTrue(any(r['seccion']=='Imagen Milei' and 'Dic-26' in r for r in self.D['COBERTURA']))
        gest=next(r for r in self.D['COBERTURA'] if r['seccion']=='Gestión nacional')
        self.assertEqual(sum(x.startswith('Proyección') for x in gest['Oct-26']['fuentes']),1)
    def test_contrato_rechaza_duplicado_y_salto(self):
        import copy
        sys.path.insert(0,str(ROOT/'scripts'))
        from validar_lote_opinion import validar
        with (ROOT/'data/bases/nivel2_extracto_radar.tsv').open() as f:n2={r['fila']:r for r in csv.DictReader(f,delimiter='\t')}
        cfg=copy.deepcopy(self.M);cfg['lote_opinion']['series'][0]['filas']=[1138,2661]
        with self.assertRaises(ValueError): validar(cfg,n2,list(self.A.values()))
        cfg=copy.deepcopy(self.M);cfg['asignaciones'].append({'ruta':'GESTION.Proyección.aprob','fila':2478})
        with self.assertRaises(ValueError): validar(cfg,n2,list(self.A.values()))
        cfg=copy.deepcopy(self.M);cfg['lote_opinion']['excepciones'].pop('Isasi_sep')
        with self.assertRaises(ValueError): validar(cfg,n2,list(self.A.values()))
    def test_dc_escala_corte_aislado(self):
        for g in self.M['evolucion']:
            for f in g['filas']:
                if any(x.get('fila') in range(2421,2439) for x in f['celdas']):
                    self.assertEqual(len(f['celdas']),1)
                    self.assertIn('escala',f['nota'])
