import os
from tinydb import TinyDB, Query
from dotenv import load_dotenv
load_dotenv()

DOCUMENTS_FOLDER = os.getenv("DOCUMENTS_FOLDER", "input_docs")

db = TinyDB("documents_process.json")
Document = Query()

def inicializar_sistema():
    if not os.path.exists(DOCUMENTS_FOLDER):
        os.makedirs(DOCUMENTS_FOLDER)
        print(f"Carpeta '{DOCUMENTS_FOLDER}' creada.")


def detectar_archivos_nuevos():
    """Escanea el disco y devuelve archivos nuevos no registrados en la DB.
    No modifica la base de datos (modo manual)."""
    if not os.path.exists(DOCUMENTS_FOLDER):
        return []

    nuevos = []
    for entrada in os.listdir(DOCUMENTS_FOLDER):
        ruta_completa = os.path.join(DOCUMENTS_FOLDER, entrada)
        if not os.path.isfile(ruta_completa):
            continue

        nombre, extension = os.path.splitext(entrada)
        if not db.contains((Document.nombre == nombre) & (Document.tipo == extension)):
            nuevos.append({
                "nombre": nombre,
                "tipo": extension,
                "estado": "insert"
            })

    return nuevos


def detectar_archivos_eliminados():
    """Revisa la DB y devuelve archivos que ya no existen en disco.
    No modifica la base de datos (modo manual)."""
    if not os.path.exists(DOCUMENTS_FOLDER):
        return [{"nombre": a["nombre"], "tipo": a["tipo"], "estado": "delete"} for a in db.all()]

    eliminados = []
    for archivo in db.all():
        ruta_archivo = os.path.join(DOCUMENTS_FOLDER, archivo["nombre"] + archivo["tipo"])
        if not os.path.isfile(ruta_archivo):
            eliminados.append({
                "nombre": archivo["nombre"],
                "tipo": archivo["tipo"],
                "estado": "delete"
            })

    return eliminados


def analizar_carpeta():
    """Analiza la carpeta de documentos y devuelve los archivos encontrados."""
    if not os.path.exists(DOCUMENTS_FOLDER):
        return []

    archivos = []
    for entrada in os.listdir(DOCUMENTS_FOLDER):
        ruta_completa = os.path.join(DOCUMENTS_FOLDER, entrada)
        if not os.path.isfile(ruta_completa):
            continue
        nombre, extension = os.path.splitext(entrada)
        archivos.append({"nombre": nombre, "tipo": extension})
    return archivos


def registrar_archivos_en_db(archivos):
    """Añade cada archivo de la lista a TinyDB con estado 'insert'."""
    for archivo in archivos:
        if not db.contains(
            (Document.nombre == archivo["nombre"]) & (Document.tipo == archivo["tipo"])
        ):
            db.insert({
                "nombre": archivo["nombre"],
                "tipo": archivo["tipo"],
                "estado": "insert"
            })


def marcar_eliminados_en_db():
    """Marca con estado 'delete' los registros de TinyDB cuyos archivos ya no existen en disco."""
    for archivo in db.all():
        ruta = os.path.join(DOCUMENTS_FOLDER, archivo["nombre"] + archivo["tipo"])
        if not os.path.isfile(ruta):
            db.update(
                {"estado": "delete"},
                (Document.nombre == archivo["nombre"]) & (Document.tipo == archivo["tipo"])
            )
