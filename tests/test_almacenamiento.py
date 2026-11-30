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
