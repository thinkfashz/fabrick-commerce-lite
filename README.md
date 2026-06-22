# Luna Nails Atelier / Fabrick Commerce Lite

Tienda elegante de esmaltes, uñas, limpieza y servicios de pintado de uñas, optimizada para Android + Termux y preparada para vender en Chile con moneda CLP.

Stack obligatorio respetado:
- Python
- FastAPI
- HTML
- CSS propio
- Tailwind CDN
- Alpine.js
- JavaScript mínimo
- Carrito funcional
- Checkout serio con nombre, WhatsApp, dirección, entrega y pago
- Botón para generar mensaje de pedido en WhatsApp
- Mini carrito flotante/drawer
- Admin visual con KPIs de ventas, pedidos, productos activos y stock bajo
- Login admin en `/login.html` con sesión HttpOnly firmada, middleware para proteger `/admin.html` y `/api/admin/*`, headers de seguridad y animaciones de carga livianas
- Imágenes reales libres desde Pexels/Unsplash
- Moneda CLP para Chile
- Loader de entrada de 1 segundo
- Fondo animado suave
- Logo de esmalte interactivo: se destapa y simula una gota
- Simulación de uñas animadas manipulables con selector de color
- Sin React
- Sin Next
- Sin TypeScript
- Sin NestJS

## Arranque rápido

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite
sh scripts/start_full.sh
```

También puedes usar el comando directo creado para esta tienda:

```sh
/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite/activar_luna_nails.sh
```

Este comando levanta PocketBase en `127.0.0.1:8090` y la tienda FastAPI en `127.0.0.1:8000`. Para detener:

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite
sh scripts/stop_full.sh
```

## Acceso público temporal

Para compartir la tienda mientras el teléfono/Hermes mantenga el túnel activo:

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite
sh scripts/start_public_tunnel.sh
```

El script imprime un enlace HTTPS temporal y lo guarda en:

```text
/sdcard/Documents/Fabrick/Fabrick-Hermes/08_logs/luna-nails-public-url.txt
```

Para apagar el enlace público:

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite
sh scripts/stop_public_tunnel.sh
```

El enlace público bloquea `/admin.html` y `/api/admin/*` para no exponer el panel administrativo por el túnel.

Abre:
- Tienda: http://127.0.0.1:8000
- Colección: http://127.0.0.1:8000/productos.html
- Carrito: http://127.0.0.1:8000/carrito.html
- Admin app: http://127.0.0.1:8000/admin.html
- Login admin: http://127.0.0.1:8000/login.html
- Estado API: http://127.0.0.1:8000/api/health

## Seguridad del admin

El panel `/admin.html` y los endpoints `/api/admin/*` quedan protegidos por middleware.

Variables recomendadas antes de iniciar:

```sh
export ADMIN_PASSWORD='cambia-esta-clave'
export ADMIN_SECRET='secreto-largo-local'
```

Si no defines `ADMIN_PASSWORD`, la clave local de desarrollo es `fabrick-admin`. No uses la clave por defecto en demos públicas.

## PocketBase

La app busca PocketBase en `PB_URL`, configurado en `.env`:

```sh
PB_URL=http://127.0.0.1:8090
```

Si usas PocketBase en Termux real o externo, cambia esa URL y reinicia FastAPI.

Colecciones sugeridas:
- categorias: nombre, slug, descripcion
- productos: nombre, slug, descripcion, precio, stock, categoria, imagen, activo, tono, badge
- pedidos: cliente_nombre, cliente_contacto, whatsapp, direccion, metodo_entrega, metodo_pago, items, total, estado
- roles: nombre, permisos

Si PocketBase no está levantado o el binario no es compatible con el runtime Android/Hermes, la tienda sigue funcionando con productos demo y persiste pedidos en SQLite local:

```text
data/luna_nails.sqlite
```

En esta sesión PocketBase intentó iniciar, pero el binario local respondió `unexpected e_type: 2`; por eso la base activa verificada quedó en SQLite local hasta instalar un binario PocketBase compatible con el entorno.
