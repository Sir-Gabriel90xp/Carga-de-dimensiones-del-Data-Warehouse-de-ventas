"""Pruebas reproducibles de carga incremental, sin tocar la base anterior."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT = Path(__file__).resolve().parent

def sql(name):
    return (ROOT / name).read_text(encoding='utf-8')

def script(db, name):
    # Los scripts suministrados no contienen punto y coma dentro de literales.
    for statement in sql(name).split(';'):
        if statement.strip():
            db.execute(statement)

def totals(db):
    return db.execute('SELECT count(*),coalesce(sum(cantidad),0),coalesce(sum(importe_centavos),0) FROM FactVentas').fetchone()

def load(db, name, expected, expected_totals):
    with db:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('SELECT count(*) FROM stg_ventas WHERE cantidad<=0 OR precio_centavos<0').fetchone()[0]:
            raise ValueError('Medidas inválidas')
        script(db,'carga_dimensiones.sql')
        n=db.execute('SELECT count(*) FROM stg_ventas').fetchone()[0]
        if db.execute('SELECT count(*) FROM candidatos').fetchone()[0]!=n:
            raise ValueError('Dimensión sin correspondencia')
        new=db.execute('SELECT count(*) FROM candidatos c LEFT JOIN FactVentas f USING(linea_id) WHERE f.linea_id IS NULL').fetchone()[0]
        before=db.total_changes
        script(db,'carga_facts.sql')
        writes=db.total_changes-before
        updated=writes-new
        assert (new,updated,n-writes)==expected
        assert not db.execute('SELECT * FROM candidatos EXCEPT SELECT * FROM FactVentas').fetchall()
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert totals(db)==expected_totals
    print(f'{name}: nuevas={new}, modificadas={updated}, sin cambios={n-writes}, escrituras={writes}')
    print(f'  FactVentas: {expected_totals[0]} filas | {expected_totals[1]} unidades | RD$ {expected_totals[2]/100:,.2f} | FK: 0')

def main():
    with TemporaryDirectory() as tmp, sqlite3.connect(Path(tmp)/'pruebas.sqlite') as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript(sql('modelo.sql')+sql('origen.sql')+sql('candidatos.sql'))
        print('SQLite', sqlite3.sqlite_version)
        load(db,'P01 Carga inicial',(6,0,0),(6,10,820000))
        load(db,'P02 Recarga idéntica',(0,0,6),(6,10,820000))
        with db:
            db.execute('DELETE FROM stg_ventas')
            db.execute("INSERT INTO stg_ventas VALUES (7,'2026-11-03','P01','Camiseta','Ropa','C01','Cliente Uno','Minorista','S01','Centro','Bayaguana',2,70000)")
        load(db,'P03 Lote nuevo',(1,0,0),(7,12,960000))
        load(db,'P04 Repetición del lote',(0,0,1),(7,12,960000))
        with db:
            db.execute('UPDATE stg_ventas SET cantidad=3 WHERE linea_id=7')
        load(db,'P05 Corrección de venta',(0,1,0),(7,13,1030000))
        with db:
            db.execute('UPDATE stg_ventas SET cantidad=-1 WHERE linea_id=7')
        try:
            load(db,'P06 Lote inválido',(0,0,0),(7,13,1030000))
            raise AssertionError('Debió rechazarse')
        except ValueError as ex:
            assert totals(db)==(7,13,1030000)
            print(f'P06 Rechazo: {ex}; destino intacto; FK: 0')
        print('RESULTADO: 6/6 pruebas aprobadas')
        print('Datos nuevos y correcciones: ficticios, exclusivamente para pruebas.')
if __name__=='__main__':
    main()
