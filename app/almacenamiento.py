"""Respaldos ya creados: listar, verificar, restaurar y revisar el espacio libre."""
import contextlib
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
# Formato del nombre: <trabajo>_AAAA-MM-DD_HHMM[_inc].tar.gz
PATRON = re.compile(
    r"^(?P<nombre>.+)_(?P<fecha>\d{4}-\d{2}-\d{2})_(?P<hora>\d{4})(?P<inc>_inc)?\.tar\.gz$"
)
def formatear_tamano(num_bytes):
    """Convierte bytes a un texto legible (B, KB, MB, GB)."""
    valor = float(num_bytes)
    for unidad in ("B", "KB", "MB"):
        if valor < 1024:
            return f"{valor:.0f} B" if unidad == "B" else f"{valor:.1f} {unidad}"
        valor /= 1024
    return f"{valor:.1f} GB"

def listar_respaldos(trabajo):
    """Respaldos del trabajo en su carpeta de destino, del más nuevo al más antiguo."""
    destino = Path(trabajo["destino"]).expanduser()
    if not destino.is_dir():
        return []
    respaldos = []
    for archivo in destino.iterdir():
        m = PATRON.match(archivo.name)
        if not m or m["nombre"] != trabajo["nombre"] or not archivo.is_file():
            continue
        try:
            momento = datetime.strptime(f"{m['fecha']} {m['hora']}", "%Y-%m-%d %H%M")
        except ValueError:
            continue
        respaldos.append(
            {
                "nombre": archivo.name,
                "ruta": str(archivo),
                "tamano": archivo.stat().st_size,
                "fecha": momento.strftime("%Y-%m-%d %H:%M"),
                "momento": momento,
                "incremental": bool(m["inc"]),
            }
        )
    respaldos.sort(key=lambda r: (r["momento"], r["nombre"]), reverse=True)
    return respaldos

def verificar(ruta):
    """Comprueba la integridad con `tar -tzf`. Devuelve (ok, mensaje)."""
    if not Path(ruta).is_file():
        return False, "El archivo no existe."
    try:
        r = subprocess.run(
            ["tar", "-tzf", str(ruta)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return False, "No se encontró el comando tar."
    if r.returncode == 0:
        return True, "Integridad correcta (tar -tzf terminó sin errores)."
    detalle = (r.stderr.strip().splitlines() or ["error desconocido"])[-1]
    return False, f"Respaldo dañado (código {r.returncode}): {detalle}"

def restaurar(ruta, carpeta):
    """Extrae el respaldo en `carpeta` (la crea si no existe). Devuelve (ok, mensaje)."""
    ruta = Path(ruta)
    destino = Path(carpeta).expanduser().resolve()
    if not ruta.is_file():
        return False, "El respaldo no existe."
    if destino in {Path("/"), Path.home().resolve()}:
        return False, "Elige una carpeta de prueba, no / ni la carpeta personal completa."
    destino.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        ["tar", "-xzf", str(ruta), "-C", str(destino)],
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode != 0:
        return False, f"tar falló (código {r.returncode}): {r.stderr.strip()}"
    return True, f"Restaurado en {destino}"

def tamano_carpeta(carpeta):
    """Suma el tamaño de todos los archivos de la carpeta (cota superior del respaldo)."""
    total = 0
    for base, _carpetas, archivos in os.walk(carpeta):
        for nombre in archivos:
            with contextlib.suppress(OSError):
                total += os.lstat(os.path.join(base, nombre)).st_size
    return total
def espacio_libre(destino):
    """Bytes libres en el disco del destino (aunque la carpeta aún no exista)."""
    ruta = Path(destino).expanduser()
    while not ruta.exists() and ruta != ruta.parent:
        ruta = ruta.parent
    return shutil.disk_usage(ruta).free
def revisar_espacio(origen, destino):
    """Compara el tamaño del origen con el espacio libre. Devuelve (ok, mensaje)."""
    necesario = tamano_carpeta(origen)
    libre = espacio_libre(destino)
    if libre < necesario:
        return False, (
            f"Espacio insuficiente: se necesitan hasta {formatear_tamano(necesario)} "
            f"y solo hay {formatear_tamano(libre)} libres."
        )
    return True, f"Espacio libre en el destino: {formatear_tamano(libre)}."
