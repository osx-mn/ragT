"""
Copia del sistema de detección automática original.
Reutilizable en otros proyectos.
"""

import os
from tinydb import TinyDB, Query
from dotenv import load_dotenv
load_dotenv()

DOCUMENTS_FOLDER = os.getenv("DOCUMENTS_FOLDER", "input_docs")

# Configuración de DB y Carpeta
db = TinyDB("documents_process.json")
Document = Query()

def inicializar_sistema():
    if not os.path.exists(DOCUMENTS_FOLDER):
        os.makedirs(DOCUMENTS_FOLDER)
        print(f"Carpeta '{DOCUMENTS_FOLDER}' creada.")

def detectar_cambios_en_archivos():
    #===== Obtener lista de archivos reales en la carpeta =====#
    archivos_en_disco = os.listdir(DOCUMENTS_FOLDER)
    print(f"archivos en discoooo: {archivos_en_disco}")
    
    queue = []

    #===== determinar si un archivo ha sido eliminado =====#
    # si un archivo se remueve de la carpeta, se debe remover del vector store
    # se remueve del archivo JSON   

    archivos_en_db = db.all()
    archivos_en_db = [archivo['nombre']+archivo['tipo'] for archivo in archivos_en_db]

    for archivo in archivos_en_db:
        ruta_archivo= os.path.join(DOCUMENTS_FOLDER, archivo)
        if not os.path.isfile(ruta_archivo):
            nombre, extension= archivo.split(".")
            queue.append({
                "nombre": nombre,
                "tipo": "."+extension,
                "estado": "delete"
            })
            
            db.remove(Document.nombre == nombre)
            print(f"Archivo eliminado de la base de datos: {archivo}")

    #===== determinar si un nuevo archivo ha sido agregado =====#
    # lee el disco y compara con el archivo JSON para determinar si hay nuevos archivos
    # si hay nuevos archivos, se agregan al vector store y al archivo JSON

    for nombre_archivo in archivos_en_disco:

        nombre, extension = os.path.splitext(nombre_archivo)
        
        if not db.contains((Document.nombre == nombre) & (Document.tipo == extension)):
            queue.append({
                "nombre": nombre,
                "tipo": extension,
                "estado": "insert"
            })
            
            db.insert({"nombre": nombre, "tipo": extension})
            print(f"Nuevo archivo detectado y registrado: {nombre_archivo}")
    
    #===== imprimir cambios detectados =====#
    if queue:
        print("\nCambios detectados:")
        for cambio in queue:
            print(f"Estado: {cambio['estado']}, Archivo: {cambio['nombre'] + cambio['tipo']}")
    else:
        print("No se detectaron cambios en los archivos.")
    
    return queue
