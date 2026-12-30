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

    def test_cierre_27dic_puntual(self):
        grupos = self.D['LOTE_27DIC']
        items = [i for g in grupos for i in g['items']]
        self.assertEqual(sorted(i['fila'] for i in items), list(range(3027,3134)))
        self.assertEqual(len({i['id_registro'] for i in items}), 107)
        self.assertEqual({g['tab'] for g in grupos}, {'imagen','voto','agenda','indicadores'})
        v = {i['fila']: i['valor'] for i in items}
        self.assertEqual([v[i] for i in [3027,3028,3029,3030,3031,3032,3033,3034]], [37,60,41,58,36.3,53.2,36.9,55.3])
        self.assertEqual(self.D['IMG']['Zentrix']['pos'][self.D['MI'].index('Nov-26')],36.9)
        self.assertEqual(self.D['IMG']['Zentrix']['neg'][self.D['MI'].index('Nov-26')],55.3)
        self.assertIsNone(self.D['GESTION']['Zentrix']['aprob'][self.D['MG'].index('Nov-26')])
        self.assertEqual(len([t for t in self.T if t['ruta'].startswith('LOTE_27DIC.')]),107)
        self.assertFalse(any(g['fila_n1']==527 for g in grupos))
        self.assertEqual(self.D['ICG'][self.D['MESI'].index('Nov-26')],2.04)

    def test_dirigentes_diciembre_pulso_puntual(self):
        g = next(g for g in self.D['EVOL']['imagen'] if g['titulo']=='Imagen de otros dirigentes · series por consultora')
        f = [f for f in g['filas'] if f['consultora']=='Pulso Research' and 'Dic-26' in f['celdas']]
        self.assertEqual(len(f),10)
        self.assertTrue(all(x['n']==1 and x['delta'] is None and x['evidencia']=='MEDIA' for x in f))
        c = {x['celdas']['Dic-26']['fila']: x['celdas']['Dic-26']['v'] for x in f}
        self.assertEqual(c, {2543:45.7,2544:51.8,2545:40.8,2546:52.3,2553:38.6,2554:55.9,2555:38.1,2556:56.3,2557:27.2,2558:67.8})
        self.assertTrue(all(x['celdas']['Dic-26']['file_id']=='1X0yw6ZJY1YD3jVJ7ubc5ic4y20rUzO0O' for x in f))

    def test_corte_29dic_pba_solo_territorio(self):
        territorio=json.loads((ROOT/'data/provincias_data.json').read_text(encoding='utf-8'))
        pba=[g for g in territorio['tarjetas'] if g['provincia_canonica']=='Buenos Aires']
        items=[r for g in pba for r in g['items']]
        self.assertEqual(len(items),197)
        self.assertEqual(len({i['id_registro'] for i in items}),197)
        self.assertEqual(len([r for r in items if 3172<=r['fila']<=3223]),52)
        self.assertEqual(len([r for r in items if 2871<=r['fila']<=2891]),21)
        self.assertEqual(len([r for r in items if 3003<=r['fila']<=3026]),24)
        self.assertNotIn('PBA_PUNTUAL', self.D)
        self.assertEqual(self.D['META']['puntuales'], 107 + 8 + 301)
        pba_ids={r['id_registro'] for r in items}
        pba_rows={r['fila'] for r in items}
        self.assertTrue(pba_ids.isdisjoint({i['id_registro'] for g in self.D['LOTE_27DIC'] for i in g['items']}))
        self.assertFalse(any(t['fila'].isdigit() and int(t['fila']) in pba_rows for t in self.T))
        self.assertNotIn('ZUBANCORDOBA_2026_12_PBA', json.dumps(self.D['PARES']))
        self.assertNotIn('ZUBANCORDOBA_2026_12_PBA', json.dumps(self.D['EVOL']))
        self.assertNotIn('DCCONSULTORES_2026_11_PBA', json.dumps(self.D))
        html=(ROOT/'index.html').read_text(encoding='utf-8')
        self.assertNotIn('votoPBA', html)
        self.assertNotIn('renderPBA', html)
        self.assertNotIn('pba_puntual_22dic', (ROOT/'data/radar_mapping.json').read_text())

    def test_voto_nacional_jurisdiccion_en_n2(self):
        with (ROOT/'data/bases/nivel2_identidades.tsv').open(encoding='utf-8') as f:
            identities={int(r['fila']):r for r in csv.DictReader(f,delimiter='\t')}
        for g in self.D['EVOL']['voto']:
            for f in g['filas']:
                for c in f['celdas'].values():
                    if c.get('base')=='nivel2_indicadores':
                        self.assertEqual(identities[int(c['fila'])]['jurisdiccion'],'Nacional')

    def test_lote_30dic_solo_n2_puntual(self):
        grupos=self.D['LOTE_30DIC']
        self.assertEqual(len(grupos),29)
        with (ROOT/'data/bases/nivel2_lote_2026-12-30.tsv').open(encoding='utf-8') as f:
            origen={int(r['fila']):r for r in csv.DictReader(f,delimiter='\t')}
        items=[(g,p,r) for g in grupos for p in g['preguntas'] for r in p['items']]
        self.assertEqual(len(items),301)
        self.assertEqual(len({r['id_registro'] for g,p,r in items}),301)
        self.assertEqual({r['fila'] for g,p,r in items},set(origen))
        self.assertEqual({g['id_informe'] for g in grupos},set(r['id_informe'] for r in origen.values()))
        self.assertEqual(len({g['id_informe'] for g in grupos}),15)
        self.assertEqual({r['fila'] for g,p,r in items if r['proyeccion']},{2700,2701})
        self.assertEqual({r['fila'] for g,p,r in items if g['capa']=='SL'},set(range(3134,3142)))
        self.assertEqual({r['fila'] for g,p,r in items if g['capa']=='TEM'},set(range(3142,3146)))
        self.assertEqual({r['fila'] for g,p,r in items if g['tab']=='territorio'},set(range(3384,3400)))
        for g,p,r in items:
            o=origen[r['fila']]
            self.assertEqual(o['estado_fila'],'ok')
            self.assertEqual(r['valor'],float(o['resultado'].replace(',','.')))
            for k in ('id_indicador','id_registro','pregunta_original','categoria_respuesta','universo','jurisdiccion','unidad'):
                self.assertEqual(r[k],o[k])
            self.assertEqual(p['pregunta'],o['pregunta_original'])
            if g['tab']=='voto':
                self.assertEqual(r['jurisdiccion'],'Nacional')
            if r['secundaria']:
                self.assertTrue(all(u in o['observaciones'] for u in r['fuentes']))
            if r['fila'] in range(3309,3313):
                self.assertTrue(r['id_indicador'].endswith('_DC'))
        trazas=[t for t in self.T if t['ruta'].startswith('LOTE_30DIC.')]
        self.assertEqual(len(trazas),301)
        self.assertEqual({int(t['fila']) for t in trazas},set(origen))
        self.assertTrue(all(t['estado']=='puntual' for t in trazas))
        self.assertFalse(any(t['fila'].isdigit() and int(t['fila']) in origen
                             for t in self.T if not t['ruta'].startswith('LOTE_30DIC.')))
        for g in grupos:
            self.assertNotIn(g['id_informe'],json.dumps(self.D['PARES']))
            self.assertNotIn(g['id_informe'],json.dumps(self.D['EVOL']))

    def test_icc_noviembre_primario(self):
        self.assertEqual(self.D['KPI']['ICC']['valor'], 42.95)
        self.assertEqual(self.D['ICC'][self.D['MESI'].index('Nov-26')], 40.99)
        for n in range(2997,3003):
            t = [r for r in self.T if r['fila']==str(n)]
            self.assertTrue(t and all(r['file_id']=='1cenfcVr_wGlD1vnwVL1lGzOPEx2rB9VZ' and not r['secundaria'] for r in t))
        self.assertEqual([self.D[k][-1] for k in ('ICC','ICC_CABA_13','ICC_GBA_14','ICC_INT_13')],[42.95,45.66,40.05,46.6])
        self.assertEqual(next(s['ultima']['valor'] for s in self.D['SEMAFORO'] if s['indicador']=='Expectativas económicas'),49.76)
        for n in range(2547,2553):
            t = [r for r in self.T if r['fila']==str(n)]
            self.assertTrue(t, f'ICC N2 {n} sin trazabilidad')
            self.assertTrue(all(r['file_id']=='10POIuBWidK3Apbxj2K73PxqmMvwCs2-u' and not r['secundaria'] for r in t))
        self.assertFalse(next(t for t in self.D['ENCABEZADO']['publicados'] if t.get('serie')=='ICC')['secundaria'])

    def test_icg_octubre_una_sola_vez(self):
        filas = [t for t in self.T if t['ruta'] == 'ICG' and t['mes'] == 'Oct-26']
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]['fila'], '1086')
        self.assertEqual(self.D['ICG'][self.D['MESI'].index('Oct-26')], 1.95)

    def test_icg_diciembre_serie_y_cortes_aislados(self):
        g = self.D['ICG_DIC']
        self.assertEqual((g['fila_n1'], g['n_indicadores_n2']), (534,9))
        self.assertEqual([(r['mes'],r['valor'],r['fila']) for r in g['serie_total']],
                         [('Oct-26',1.95,1086),('Nov-26',2.04,1788),('Dic-26',1.94,3163)])
        self.assertEqual(self.D['ICG'][self.D['MESI'].index('Dic-26')],1.94)
        self.assertEqual(self.D['KPI']['ICG']['var_oficial']['valor'],-4.7)
        self.assertEqual(g['variacion_anual_informada'],-21.3)
        self.assertEqual([(r['valor'],r['variacion_mensual_informada'],r['comparabilidad']) for r in g['componentes']],
                         [(2.37,-1.5,'ALTA'),(2.25,-6.2,'ALTA'),(1.98,-4.9,'ALTA'),(1.64,-2.6,'ALTA'),(1.45,-9.2,'ALTA')])
        self.assertEqual([(r['etiqueta'],r['valor'],r['comparabilidad']) for r in g['cortes_zonales']],
                         [('CABA',1.97,'MEDIA'),('GBA',1.62,'MEDIA'),('Interior',2.09,'MEDIA')])
        self.assertEqual({int(t['fila']) for t in self.T if t['ruta'].startswith('ICG_DIC.')},set(range(3164,3172)))
        self.assertFalse(any(t['fila']=='1219' and t['ruta']=='ICG' for t in self.T))

    def test_isasi_agosto_corregido(self):
        i = self.D['MG'].index('Ago-26')
        self.assertEqual(self.D['GESTION']['Isasi']['aprob'][i], 42)
        self.assertEqual(self.D['GESTION']['Isasi']['desaprob'][i], 48)

    def test_cruce_isasi_reutiliza_serie_principal(self):
        for k, grupo, eje, campo in (
            ('imgPos', 'IMG', 'MI', 'pos'),
            ('imgNeg', 'IMG', 'MI', 'neg'),
            ('gestAprob', 'GESTION', 'MG', 'aprob'),
            ('gestDesaprob', 'GESTION', 'MG', 'desaprob'),
        ):
            self.assertEqual(self.D['CROSS'][k]['data'],
                [self.D[grupo]['Isasi'][campo][self.D[eje].index(m)] for m in self.D['CROSS_MES']])
        self.assertEqual(self.D['CROSS']['imgNeg']['data'], [43,44,44,46,46])
        self.assertEqual(self.D['MI'][0], 'May-26')
        self.assertEqual(self.D['MG'][0], 'May-26')
        self.assertTrue(any(t['ruta']=='IMG.Isasi.neg' and t['fila']=='297' for t in self.T))

    def test_navegacion_imagen(self):
        html=(ROOT/'index.html').read_text(encoding='utf-8')
        for id_ in ('imagenPositiva','imagenNegativa','imagenGestion','imagenIsasi','imagenVariacion','parModulo','imagenHallazgos','imagenFuentes','imagenInicio'):
            self.assertIn('id="'+id_+'"', html)
            self.assertIn("irImagen('"+id_+"')", html)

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
            self.assertEqual(self.D[eje][-1], 'Dic-26' if eje in ('MESI', 'MI', 'MG') else 'Nov-26')
        corte = self.D['META']['corte']
        fecha = date.fromisoformat(corte['fecha'])
        self.assertIn(f'corte al {fecha:%d/%m/%Y}', corte['etiqueta'])
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('id="corteGeneral"', html)
        self.assertIn('META.corte.fecha', html)

    def test_html_no_trae_valores_embebidos(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn("fetch('./data/radar_data.json'", html)
        self.assertNotIn('const IMG=', html)
        self.assertNotIn('const GESTION=', html)

    def test_tarjetas_oficiales_dinamicas(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        for node in ('kpiIPC','kpiIPCBA','fuenteIPC','fuenteIPCacum','fuenteIPCBAacum','cortePie'):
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
    def test_cierre_18_12_giacobbe_y_management_fit(self):
        for campo, valor, fila in [('pos',33.5,2645),('neg',56.5,2646)]:
            self.assertEqual(self.D['IMG']['Giacobbe'][campo][self.D['MI'].index('Nov-26')],valor)
            tr=[x for x in self.T if x['fila']==str(fila) and x['ruta']==f'IMG.Giacobbe.{campo}']
            self.assertEqual(len(tr),1)
            self.assertIn('Universo específico no informado',tr[0]['nota'])
        for campo,valor in [('aprob',36.6),('desaprob',58.1)]:
            self.assertNotIn('M&F',self.D['GESTION'])
            self.assertEqual(self.D['ANTECEDENTES']['GESTION']['M&F'][campo][self.D['MG'].index('Sep-26')],valor)
            self.assertIsNone(self.D['ANTECEDENTES']['GESTION']['M&F'][campo][self.D['MG'].index('Oct-26')])
        self.assertFalse(any(p['cons']=='Giacobbe' and p['mes'] in ('Sep-26','Oct-26','Nov-26') for p in self.D['PARES']['pares']))
    def test_cierre_18_12_reservas_zuban_y_isasi(self):
        for f in ('2654','2655','2656'):
            self.assertEqual(self.A[f]['mes'],'12')
            self.assertEqual(self.A[f]['comparabilidad'],'MEDIA')
            self.assertTrue(self.A[f]['url'].startswith('https://misionesonline.net/'))
            self.assertEqual(any(t['fila']==f for t in self.T), f in ('2654','2655'))
        self.assertFalse(any(t['fila'] in [str(f) for f in range(2329,2335)] for t in self.T))

    def test_duplicado_y_cortes_no_elegibles(self):
        self.assertFalse(any(t['fila']=='2478' for t in self.T))
        self.assertTrue(any(t['fila']=='2525' and t['ruta']=='GESTION.Proyección.aprob' for t in self.T))
        for t in self.T:
            self.assertNotIn(t['fila'],list(map(str,range(2667,2676))))
        self.assertFalse(any(p['fila_img']==2478 or p['fila_ges']==2478 for p in self.D['PARES']['pares']))
        self.assertEqual(sum(p['cons']=='Isasi-Burdman' and p['mes']=='Sep-26' for p in self.D['PARES']['pares']),2)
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

class ControlEstructuradoN2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT/'scripts'))
        from estado_n2 import EstadoN2
        cls.reg = EstadoN2.cargar()

    def test_marcas_vigentes_y_principales(self):
        from estado_n2 import CONFIRMADO, POSIBLE, OK
        confirmed = {382:1579, 972:471, 998:296, 999:298, 1000:297, 1002:299,
                     1003:300, 1008:301, 1009:303, 1010:302, 1012:304, 1013:305,
                     1219:1086, 1220:1087, 1221:1088, 1222:1089, 1223:1090, 1224:1091,
                     1228:1150, 1230:1152, 1232:1156, 1233:1112, 1234:1114,
                     1235:1116, 1236:1119, 1237:1124, 1238:1127, 1259:1178,
                     1566:1578, 1567:1580, 1568:1588, 2377:1950, 2478:2525}
        possible = {1559:1583, 1560:1584, 1561:1585, 1562:1586, 1563:1587, 1564:1581, 1565:1582}
        for group, state in ((confirmed, CONFIRMADO),(possible, POSIBLE)):
            for f, p in group.items():
                self.assertEqual(self.reg.estado(f)['estado_fila'], state)
                self.assertEqual(self.reg.estado(f)['duplicado_de'],self.reg.estado(p)['id_registro'])
                with self.assertRaises(ValueError):
                    self.reg.exigir_publicable(f)
        for f in (1001,1004,1005,1006,1007,1011,1950,2525):
            self.assertEqual(self.reg.exigir_publicable(f)['estado_fila'], OK)
        filas=[{'fila':str(f),'id_registro':self.reg.estado(f)['id_registro']} for f in [*confirmed,*possible,1001]]
        self.assertEqual(len(self.reg.sin_confirmados(filas)),len(possible)+1)

    def test_fail_closed_y_referencia_estable(self):
        from estado_n2 import EstadoN2
        with self.assertRaises(ValueError):
            self.reg.anotar([{'fila':'998','id_registro':'N2-000296'}])
        with self.assertRaises(ValueError):
            self.reg.anotar([{'fila':'998'}])
        with self.assertRaises(ValueError):
            self.reg.estado(99999999)
        with self.assertRaises(ValueError):
            EstadoN2([{'fila':'2','id_registro':'A','estado_fila':'duplicado_confirmado','duplicado_de':'A'}])

    def test_diccionario_informe_y_excepciones(self):
        from normalizar_indicador import cargar, canonico_informe, canonico
        d=cargar()
        self.assertEqual(len(d['familias_id_informe']),13)
        for canon, aliases in d['familias_id_informe'].items():
            for a in aliases:
                self.assertEqual(canonico_informe(a+'_2026_07_NAC_EMBEBIDO',d),canon+'_2026_07_NAC_EMBEBIDO')
        for x in ('QSOCIAL_2026_11_NAC','QMONITOR_2026_11_NAC','PULSOCONSUMO_2026_10_NAC','PROYECCION_2026_07_NAC_EMBEBIDO'):
            self.assertEqual(canonico_informe(x,d),x)
        for suf, nombre in (('UDESA','ESPOP (UdeSA)'),('GIACOBBE','Giacobbe & Asociados')):
            for cat in ('POSITIVA','NEGATIVA','REGULAR','NS'):
                self.assertEqual(canonico(f'IMG_MILEI_{cat}_{suf}',d,[nombre])[0],f'IMG_MILEI_{cat}')
        self.assertEqual(canonico('GESTION_NAC_APROBACION_UDESA',d,['UDESA ESPOP'])[0],'GESTION_NACIONAL_APROBACION')
        self.assertEqual(canonico('IMG_MILEI_POSITIVA_UDESA',d,['Giacobbe'])[0],'IMG_MILEI_POSITIVA_UDESA')
        from pares_imagen_gestion import canon
        self.assertNotEqual(canon('Pulso Research','PULSOCONSUMO_2026_10_NAC'),canon('Pulso Research','PULSORESEARCH_2026_10_NAC'))

    def test_generadores_no_consumen_duplicados(self):
        from build_radar_data import construir
        D,T=construir()
        for r in T:
            if r.get('base')=='nivel2_indicadores' and r.get('fila'):
                self.reg.exigir_publicable(r['fila'])
        for r in D['PARES']['pares']:
            self.reg.exigir_publicable(r['fila_img'])
            self.reg.exigir_publicable(r['fila_ges'])
        for r in D['PARES']['cambios']:
            for k,v in r.items():
                if k.startswith('fila_'):
                    self.reg.exigir_publicable(v)
        self.assertFalse(any(str(r.get('fila'))=='2377' for r in T))
        self.assertTrue(any(str(r.get('fila'))=='1950' for r in T))
