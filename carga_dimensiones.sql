INSERT INTO DimProducto (codigo,nombre,categoria)
SELECT DISTINCT upper(trim(sku)),trim(producto),trim(categoria) FROM stg_ventas WHERE 1
ON CONFLICT(codigo) DO UPDATE SET nombre=excluded.nombre,categoria=excluded.categoria WHERE DimProducto.nombre IS NOT excluded.nombre OR DimProducto.categoria IS NOT excluded.categoria;

INSERT INTO DimCliente (codigo,nombre,segmento)
SELECT DISTINCT upper(trim(cliente_id)),trim(cliente),trim(segmento) FROM stg_ventas WHERE 1
ON CONFLICT(codigo) DO UPDATE SET nombre=excluded.nombre,segmento=excluded.segmento WHERE DimCliente.nombre IS NOT excluded.nombre OR DimCliente.segmento IS NOT excluded.segmento;

INSERT INTO DimSucursal (codigo,nombre,ciudad)
SELECT DISTINCT upper(trim(sucursal_id)),trim(sucursal),trim(ciudad) FROM stg_ventas WHERE 1
ON CONFLICT(codigo) DO UPDATE SET nombre=excluded.nombre,ciudad=excluded.ciudad WHERE DimSucursal.nombre IS NOT excluded.nombre OR DimSucursal.ciudad IS NOT excluded.ciudad;

INSERT INTO DimFecha
SELECT DISTINCT CAST(strftime('%Y%m%d',fecha) AS INTEGER), fecha,
    CAST(strftime('%Y',fecha) AS INTEGER), CAST(strftime('%m',fecha) AS INTEGER),
    CAST(strftime('%d',fecha) AS INTEGER)
FROM stg_ventas WHERE 1
ON CONFLICT(fecha_key) DO NOTHING;

