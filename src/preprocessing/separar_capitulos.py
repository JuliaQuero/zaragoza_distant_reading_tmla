# Generado por Gemini básicamente, el 2/12/26 supongo (Helio, creo) 

import os
import re

# --- CONFIGURACIÓN ---
ARCHIVO_ENTRADA = "txtoutput/zaragoza_no_trail.txt"  
CARPETA_SALIDA = "txtoutput/capitulos"


def romano_a_entero(romano):
    valores = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    prev = 0
    for letra in reversed(romano):
        valor = valores[letra]
        if valor < prev:
            total -= valor
        else:
            total += valor
        prev = valor
    return total


def separar_capitulos():
    # Crear la carpeta de salida si no existe
    os.makedirs(CARPETA_SALIDA, exist_ok=True)

    # Leer el archivo completo
    with open(ARCHIVO_ENTRADA, "r", encoding="utf-8") as f:
        texto = f.read()

    # para conseguir un buen parse en el split eliminamos saltos superfluos
    texto = re.sub(r"(\n[ \t]*){2,}", "\n", texto)
    # Patrón que busca líneas con el formato "- ROMANO -" (ej. - I -, - XXIV -)
    # Permite espacios variables alrededor de los guiones
    patron = re.compile(r"^\s*-\s*([IVX]+)\s*-\s*$", re.MULTILINE)

    # Dividir el texto manteniendo los números romanos capturados
    partes = patron.split(texto)
    print(len(partes))

    for i in range(1, len(partes), 2):
        print(i)
        romano = partes[i].strip()
        print(romano[:10])
        contenido = partes[i + 1].strip()
        print(contenido[:10])
        num_entero = romano_a_entero(romano)

        # Nombre de archivo ordenado (ej. 01_I.txt, 32_XXXII.txt)
        nombre_archivo = f"{num_entero:02d}_zaragoza.txt"
        ruta_salida = os.path.join(CARPETA_SALIDA, nombre_archivo)

        with open(ruta_salida, "w", encoding="utf-8") as f:
            f.write(f"- {romano} -\n\n{contenido}")

        print(f"Guardado: {ruta_salida}")

    print("\n¡Proceso terminado con éxito!")


if __name__ == "__main__":
    separar_capitulos()
