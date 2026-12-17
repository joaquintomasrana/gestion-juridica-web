"""IP real de quien hace el pedido, para el bloqueo por intentos fallidos (django-axes).

En Render, el pedido pasa por Cloudflare y por el balanceador de Render antes de
llegar a Django, así que REMOTE_ADDR es la IP de ese balanceador, no la del visitante.

No se usa X-Forwarded-For: Render le agrega la IP real, pero conserva lo que el
visitante haya escrito ahí. Un atacante podría inventarse una IP distinta en cada
intento y el bloqueo nunca se activaría.

Se usa CF-Connecting-IP: Cloudflare lo escribe con la IP desde la que se conectaron,
y pisa cualquier valor que mande el visitante.
"""

from django.conf import settings


def obtener_ip_cliente(request):
    if settings.EN_RENDER:
        ip = request.META.get("HTTP_CF_CONNECTING_IP")
        if ip:
            return ip
    # En tu máquina (y si faltara el encabezado) se usa la conexión directa.
    return request.META.get("REMOTE_ADDR")
