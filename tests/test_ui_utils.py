from app import ui
def test_recortar():
    assert ui.recortar("hola", 10) == "hola"
    assert ui.recortar("abcdefghij", 8) == "abcde..."
    assert ui.recortar("abcdefghij", 2) == "ab"
    assert ui.recortar("abc", -5) == ""

def test_ajustar_parte_lineas_largas():
    lineas = ui.ajustar(["una frase bastante larga para partirla en varias lineas"], 20)
    assert len(lineas) > 1
    assert all(len(linea) <= 20 for linea in lineas)
