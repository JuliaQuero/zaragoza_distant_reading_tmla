# After Gemini's code
# 1:30 AM 2026-12-30

import xml.etree.ElementTree as ET
import re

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

from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, XSD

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


if __name__ == '__main__':
    archivo = 'loc_points.kml'  
    lugares = leer_kml(archivo)
    kml_a_rdf(lugares, 'lugares.ttl')
