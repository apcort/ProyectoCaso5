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

import tarfile
from app import almacenamiento
def _crear_tar(ruta, archivos):
    """Crea un .tar.gz real con {nombre: contenido}."""
    origen = ruta.parent / "tmp_contenido"
    origen.mkdir(exist_ok=True)
    with tarfile.open(ruta, "w:gz") as tar:
        for nombre, contenido in archivos.items():
            archivo = origen / nombre
            archivo.write_text(contenido, encoding="utf-8")
            tar.add(archivo, arcname=nombre)
def test_listar_ordena_y_filtra_por_trabajo(tmp_path):
    for nombre in (
        "web_2026-11-01_1000.tar.gz",
        "web_2026-11-02_1000.tar.gz",
        "web_2_2026-11-03_1000.tar.gz",  # otro trabajo con prefijo parecido
        "notas.txt",
    ):
        (tmp_path / nombre).write_bytes(b"x" * 10)
    lista = almacenamiento.listar_respaldos({"nombre": "web", "destino": str(tmp_path)})
    assert [r["fecha"] for r in lista] == ["2026-11-02 10:00", "2026-11-01 10:00"]
    assert lista[0]["tamano"] == 10
def test_listar_destino_inexistente(tmp_path):
    assert almacenamiento.listar_respaldos({"nombre": "web", "destino": str(tmp_path / "x")}) == []
def test_verificar_correcto_y_danado(tmp_path):
    bueno = tmp_path / "web_2026-11-01_1000.tar.gz"
    _crear_tar(bueno, {"a.txt": "hola"})
    assert almacenamiento.verificar(bueno)[0] is True
    malo = tmp_path / "web_2026-11-02_1000.tar.gz"
    malo.write_bytes(b"esto no es un tar.gz")
    ok, mensaje = almacenamiento.verificar(malo)
    assert ok is False
    assert "dañado" in mensaje
def test_restaurar(tmp_path):
    respaldo = tmp_path / "web_2026-11-01_1000.tar.gz"
    _crear_tar(respaldo, {"a.txt": "hola"})
    destino = tmp_path / "restaurado"
    ok, _ = almacenamiento.restaurar(respaldo, destino)
    assert ok
    assert (destino / "a.txt").read_text(encoding="utf-8") == "hola"
def test_restaurar_rechaza_raiz(tmp_path):
    respaldo = tmp_path / "web_2026-11-01_1000.tar.gz"
    _crear_tar(respaldo, {"a.txt": "hola"})
    assert almacenamiento.restaurar(respaldo, "/")[0] is False
def test_formatear_tamano():
    assert almacenamiento.formatear_tamano(500) == "500 B"
    assert almacenamiento.formatear_tamano(2048) == "2.0 KB"
    assert almacenamiento.formatear_tamano(5 * 1024 * 1024) == "5.0 MB"
def test_espacio_libre_y_revision(tmp_path):
    (tmp_path / "datos.txt").write_text("hola", encoding="utf-8")
    assert almacenamiento.espacio_libre(tmp_path / "carpeta" / "nueva") > 0
    ok, _ = almacenamiento.revisar_espacio(tmp_path, tmp_path / "destino")
    assert ok