CREATE TEMP VIEW candidatos AS
SELECT v.linea_id,p.producto_key,c.cliente_key,s.sucursal_key,f.fecha_key,
 v.cantidad,v.cantidad*v.precio_centavos AS importe_centavos
FROM stg_ventas v
JOIN DimProducto p ON p.codigo=upper(trim(v.sku))
JOIN DimCliente c ON c.codigo=upper(trim(v.cliente_id))
JOIN DimSucursal s ON s.codigo=upper(trim(v.sucursal_id))
JOIN DimFecha f ON f.fecha=v.fecha;
