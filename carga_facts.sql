INSERT INTO FactVentas
(linea_id,producto_key,cliente_key,sucursal_key,fecha_key,cantidad,importe_centavos)
SELECT linea_id,producto_key,cliente_key,sucursal_key,fecha_key,cantidad,importe_centavos
FROM candidatos WHERE 1
ON CONFLICT(linea_id) DO UPDATE SET
 producto_key=excluded.producto_key, cliente_key=excluded.cliente_key,
 sucursal_key=excluded.sucursal_key, fecha_key=excluded.fecha_key,
 cantidad=excluded.cantidad, importe_centavos=excluded.importe_centavos
WHERE FactVentas.producto_key IS NOT excluded.producto_key
 OR FactVentas.cliente_key IS NOT excluded.cliente_key
 OR FactVentas.sucursal_key IS NOT excluded.sucursal_key
 OR FactVentas.fecha_key IS NOT excluded.fecha_key
 OR FactVentas.cantidad IS NOT excluded.cantidad
 OR FactVentas.importe_centavos IS NOT excluded.importe_centavos;
