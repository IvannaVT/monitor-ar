"""Único control de duplicados desde el extracto estructurado de AF:AH de N2.

El estado de duplicado no equivale a elegibilidad metodológica. El registro
completo es un extracto de la base, no una lista de exclusiones en código.
Las filas posibles se conservan en auditoría y no se resuelven por coincidencia.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRO = ROOT / 'data/bases/nivel2_estado_filas.tsv'
OK, CONFIRMADO, POSIBLE = 'ok', 'duplicado_confirmado', 'posible_duplicado'
ESTADOS = {OK, CONFIRMADO, POSIBLE}

class EstadoN2:
    def __init__(self, filas):
        self.por_fila, self.por_id = {}, {}
        for r in filas:
            f, ident, estado, ref = str(r['fila']), r['id_registro'], r['estado_fila'], r['duplicado_de']
            if not f.isdigit() or int(f) < 2 or not ident or f in self.por_fila or ident in self.por_id:
                raise ValueError(f'Identidad N2 ausente o repetida: {f}, {ident}')
            if estado not in ESTADOS or (estado == OK and ref) or (estado != OK and not ref):
                raise ValueError(f'Estado de duplicado inválido N2 {f}')
            self.por_fila[f] = dict(r)
            self.por_id[ident] = dict(r)
        for f, r in self.por_fila.items():
            if r['estado_fila'] == OK:
                continue
            principal = self.por_id.get(r['duplicado_de'])
            if principal is None or principal['id_registro'] == r['id_registro'] or principal['estado_fila'] != OK:
                raise ValueError(f'Referencia de duplicado ausente, circular o no principal: N2 {f}')

    @classmethod
    def cargar(cls, path=REGISTRO):
        with open(path, encoding='utf-8', newline='') as f:
            return cls(csv.DictReader(f, delimiter='\t'))

    def estado(self, fila):
        f = str(fila)
        if f not in self.por_fila:
            raise ValueError(f'N2 {f}: falta estado estructurado; actualizar extracto AF:AH')
        return self.por_fila[f]

    def anotar(self, filas):
        out = []
        for fila in filas:
            r = dict(fila)
            s = self.estado(r['fila'])
            if r.get('id_registro') != s['id_registro']:
                raise ValueError(f"Desalineación del id_registro de N2 {r['fila']}")
            r.update(id_registro=s['id_registro'], estado_duplicado=s['estado_fila'], duplicado_de=s['duplicado_de'])
            # No alterar el estado técnico/metodológico legado del extracto Radar.
            out.append(r)
        return out

    def sin_confirmados(self, filas):
        return [r for r in self.anotar(filas) if r['estado_duplicado'] != CONFIRMADO]

    def exigir_publicable(self, fila):
        s = self.estado(fila)
        if s['estado_fila'] != OK:
            raise ValueError(f"N2 {fila}: {s['estado_fila']} ({s['duplicado_de']}); no asignar a un resultado público sin resolución")
        return s
