# After Gemini's code
# 1:30 AM 2026-12-30
# 17 2026-12-30 updated with updating function

import xml.etree.ElementTree as ET
import re, os
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, XSD

def leer_kml(ruta_archivo):
    tree = ET.parse(ruta_archivo)
    root = tree.getroot()

    # Detecta automáticamente el namespace del KML (si lo tiene)
    match = re.match(r'\{(.*)\}', root.tag)
    ns = {'kml': match.group(1)} if match else {}
    prefijo = 'kml:' if ns else ''

    resultados = []

    # Itera sobre todos los Placemark, sin importar en qué Folder estén anidados
    for placemark in root.findall(f'.//{prefijo}Placemark', ns):
        name_el = placemark.find(f'{prefijo}name', ns)
        nombre = name_el.text.strip() if name_el is not None and name_el.text else 'Sin nombre'

        lon, lat = None, None

        # 1. Intentar obtener desde <LookAt>
        lookat = placemark.find(f'{prefijo}LookAt', ns)
        if lookat is not None:
            lon_el = lookat.find(f'{prefijo}longitude', ns)
            lat_el = lookat.find(f'{prefijo}latitude', ns)
            if lon_el is not None and lat_el is not None:
                lon = float(lon_el.text.strip())
                lat = float(lat_el.text.strip())

        # 2. Si no hay LookAt, obtener desde <Point>/<coordinates>
        if lon is None or lat is None:
            coords_el = placemark.find(f'.//{prefijo}coordinates', ns)
            if coords_el is not None and coords_el.text:
                # En KML el formato de coordinates siempre es: longitud,latitud[,altitud]
                # Tomamos la primera tupla (útil si fuera una línea o polígono)
                primera_tupla = coords_el.text.strip().split()[0]
                partes = primera_tupla.split(',')
                if len(partes) >= 2:
                    lon = float(partes[0])
                    lat = float(partes[1])

        resultados.append({
            'name': nombre,
            'longitude': lon,
            'latitude': lat
        })

    return resultados


def kml_a_rdf(lugares, ruta_salida='lugares.ttl'):
    g = Graph()

    GEO = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
    EX = Namespace("http://example.org/lugares/")

    g.bind("wgs84", GEO)
    g.bind("rdfs", RDFS)
    g.bind("", EX)

    for i, lugar in enumerate(lugares):
        if lugar['latitude'] is None or lugar['longitude'] is None:
            continue

        uri = EX[f"lugar_{i}"]
        g.add((uri, RDF.type, GEO.SpatialThing))
        g.add((uri, RDFS.label, Literal(lugar['name'], lang="es")))
        g.add((uri, GEO.lat, Literal(lugar['latitude'], datatype=XSD.double)))
        g.add((uri, GEO.long, Literal(lugar['longitude'], datatype=XSD.double)))

    g.serialize(destination=ruta_salida, format='turtle')

def actualizar_rdf_desde_kml(ruta_kml, ruta_ttl='../../data_zaragoza/lugares.ttl'):
    g = Graph()

    WGS84 = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
    EX = Namespace("http://example.org/lugares/")

    # Cargar el TTL existente si ya está creado
    if os.path.exists(ruta_ttl):
        g.parse(ruta_ttl, format='turtle')

    g.bind("wgs84", WGS84)
    g.bind("rdfs", RDFS)
    g.bind("ex", EX)

    # 1. Recoger todos los labels existentes (normalizados)
    labels_existentes = set()
    for _, _, label in g.triples((None, RDFS.label, None)):
        #print(label)
        labels_existentes.add(str(label).strip())

    # 2. Encontrar el índice más alto en las URIs ex:lugar_i
    max_id = -1
    patron_id = re.compile(r'lugar_(\d+)$')
    for sujeto in g.subjects():
        m = patron_id.search(str(sujeto))
        if m:
            num = int(m.group(1))
            if num > max_id:
                max_id = num

    siguiente_id = max_id + 1
    #print(siguiente_id)

    # 3. Leer el KML y añadir solo los nombres que no existan
    lugares_kml = leer_kml(ruta_kml)
    anadidos = 0

    for lugar in lugares_kml:
        nombre = lugar['name']
        nombre_norm = nombre.strip().lower()

        if nombre_norm in labels_existentes:
            #print(nombre_norm)
            continue

        uri = EX[f"lugar_{siguiente_id}"]
        g.add((uri, RDF.type, WGS84.SpatialThing))
        g.add((uri, RDFS.label, Literal(nombre, lang="es")))
        g.add((uri, WGS84.lat, Literal(str(lugar['latitude']), datatype=XSD.decimal)))
        g.add((uri, WGS84.long, Literal(str(lugar['longitude']), datatype=XSD.decimal)))

        # Añadimos al set para evitar duplicados dentro del mismo KML
        labels_existentes.add(nombre_norm)
        siguiente_id += 1
        anadidos += 1

    # 4. Guardar el archivo actualizado
    g.serialize(destination=ruta_ttl, format='turtle')
    print(f"Actualización completada: {anadidos} lugares nuevos añadidos en '{ruta_ttl}'.")
    print(f"Próximo ID disponible: lugar_{siguiente_id}")

if __name__ == '__main__':
    # First generation of file
    #archivo = 'loc_points.kml'  
    #lugares = leer_kml(archivo)
    #kml_a_rdf(lugares, '../../data_zaragoza/lugares.ttl')

    # File update
    actualizar_rdf_desde_kml('loc_points.kml', '../../data_zaragoza/lugares.ttl')
