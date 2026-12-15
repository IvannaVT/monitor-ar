import csv,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from normalizar_indicador import cargar,canonico

class OpinionPrecontrol(unittest.TestCase):
    def test_exclusiones_y_normalizacion(self):
        for name in ("nivel2_extracto_radar.tsv","nivel2_extracto_pares.tsv"):
            with (ROOT/'data/bases'/name).open(encoding='utf-8') as f:
                rows=list(csv.DictReader(f,delimiter='\t'))
            by_row={int(r["fila"]):r for r in rows}
            self.assertFalse({1230,1234,2377}&by_row.keys(),name)
            for row in (1114,1152,1950,1240):
                self.assertEqual(by_row[row]["id_indicador"],"IMG_MILEI_POSITIVA")
            self.assertFalse(any(r["id_indicador"] in ("IMG_MILEI_POSITIVA_NAC","IMG_MILEI_NEGATIVA_NAC") for r in rows))
    def test_mapping_no_referencia_excluidos(self):
        cfg=json.loads((ROOT/'data/radar_mapping.json').read_text(encoding='utf-8'))
        def walk(v):
            if isinstance(v,dict):
                for k,x in v.items():
                    if k=="fila": self.assertNotIn(int(x),{1230,1234,2377})
                    else: walk(x)
            elif isinstance(v,list):
                for x in v: walk(x)
        walk(cfg)
        self.assertEqual(cfg["evolucion"][32]["filas"][0]["celdas"][0]["fila"],1950)
    def test_ids_nacionales_y_territoriales(self):
        d=cargar()
        self.assertEqual(canonico("IMG_MILEI_POSITIVA_NAC",d)[0],"IMG_MILEI_POSITIVA")
        self.assertEqual(canonico("IMG_MILEI_NEGATIVA_NAC",d)[0],"IMG_MILEI_NEGATIVA")
        self.assertEqual(canonico("IMG_MILEI_POSITIVA_PBA",d)[0],"IMG_MILEI_POSITIVA_PBA")
        self.assertEqual(canonico("ICC_CIF_CABA",d)[0],"ICC_CIF_CABA")
        self.assertEqual(canonico("GESTION_DESAPROBACION_QSOCIAL",d,{"QSOCIAL"})[0],"GESTION_DESAPROBACION")
        self.assertEqual(canonico("ECONO_SITUACION_PAIS_POSITIVA_QSOCIAL",d,{"QSOCIAL"})[0],"ECONOMIA_SITUACION_PAIS_POSITIVA")
        self.assertEqual(canonico("ECONO_SITUACION_PAIS_NEGATIVA_QSOCIAL",d,{"QSOCIAL"})[0],"ECONOMIA_SITUACION_PAIS_NEGATIVA")

if __name__=="__main__": unittest.main()
