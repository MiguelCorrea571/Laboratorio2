import networkx as nx
import matplotlib.pyplot as plt
import math
import csv
import folium

def distancia_geografica(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distancia = R * c
    return distancia

class Grafo:
    def __init__(self):
        self.grafo = {}

    def añadir_vertice(self, vertice):
        if vertice not in self.grafo:
            self.grafo[vertice] = {}

    def añadir_arista(self, vertice1, vertice2, peso):
        self.añadir_vertice(vertice1)
        self.añadir_vertice(vertice2)
        if vertice2 in self.grafo[vertice1]:
            peso_existente = self.grafo[vertice1][vertice2]
            if peso < peso_existente:
                self.grafo[vertice1][vertice2] = peso
                self.grafo[vertice2][vertice1] = peso
        else:
            self.grafo[vertice1][vertice2] = peso
            self.grafo[vertice2][vertice1] = peso

    def display(self):
        for vertice, aristas in self.grafo.items():
            print(f"Vértice {vertice} tiene como conexiones a:")
            for vecino, peso in aristas.items():
                if peso:
                    print(f"  - {vecino} (peso: {peso})")
                else:
                    print(f"  - {vecino}")

    def draw_map(self, coordenadas):
        mapa = folium.Map(location=[0, 0], zoom_start=2)
        for codigo, (lat, lon) in coordenadas.items():
            folium.Marker(
                location=[lat, lon],
                popup=f"Aeropuerto: {codigo}",
                icon=folium.Icon(color='blue', icon='plane', prefix='fa')
            ).add_to(mapa)
        for vertice, aristas in self.grafo.items():
            if vertice in coordenadas:
                for vecino in aristas:
                    if vecino in coordenadas:
                        lat1, lon1 = coordenadas[vertice]
                        lat2, lon2 = coordenadas[vecino]
                        folium.PolyLine(
                            [(lat1, lon1), (lat2, lon2)],
                            color="red", weight=1, opacity=0.6
                        ).add_to(mapa)
        mapa.save("mapa_aeropuertos.html")
        print("Mapa generado: abre 'mapa_aeropuertos.html' en tu navegador.")

    def contar_vertices(self):
        total_vertices = len(self.grafo)
        print(f"El grafo tiene {total_vertices} vértices en total.")
        return total_vertices

    def exportar_gephi(self, nombre_archivo="grafo.graphml"):
        G = nx.Graph()
        for vertice, aristas in self.grafo.items():
            for vecino, peso in aristas.items():
                G.add_edge(vertice, vecino, peso=peso)
        nx.write_graphml(G, nombre_archivo)
        print(f"Grafo exportado como {nombre_archivo}. Puedes abrirlo en Gephi o Cytoscape.")

    def arbol_expansion_minima(self):
        aristas = []
        for v1, vecinos in self.grafo.items():
            for v2, peso in vecinos.items():
                if (v2, v1, peso) not in aristas:
                    aristas.append((v1, v2, peso))
        aristas.sort(key=lambda x: x[2])
        padre = {}
        rango = {}

        def encontrar(v):
            if padre[v] != v:
                padre[v] = encontrar(padre[v])
            return padre[v]

        def unir(v1, v2):
            raiz1 = encontrar(v1)
            raiz2 = encontrar(v2)
            if raiz1 != raiz2:
                if rango[raiz1] < rango[raiz2]:
                    padre[raiz1] = raiz2
                elif rango[raiz1] > rango[raiz2]:
                    padre[raiz2] = raiz1
                else:
                    padre[raiz2] = raiz1
                    rango[raiz1] += 1

        for vertice in self.grafo:
            padre[vertice] = vertice
            rango[vertice] = 0

        mst_total = 0
        mst_aristas = []
        for v1, v2, peso in aristas:
            if encontrar(v1) != encontrar(v2):
                unir(v1, v2)
                mst_total += peso
                mst_aristas.append((v1, v2, peso))

        componentes = {}
        for vertice in self.grafo:
            raiz = encontrar(vertice)
            componentes.setdefault(raiz, []).append(vertice)

        if len(componentes) == 1:
            print(f"El grafo es conexo. Peso total del árbol de expansión mínima: {mst_total:.10f}")
        else:
            print(f"El grafo no es conexo. Tiene {len(componentes)} componentes.")
            pesos_por_componente = {}
            for v1, v2, peso in mst_aristas:
                raiz = encontrar(v1)
                pesos_por_componente[raiz] = pesos_por_componente.get(raiz, 0) + peso
            for i, (raiz, vertices) in enumerate(componentes.items(), start=1):
                peso = pesos_por_componente.get(raiz, 0)
                print(f"Componente {i}: {len(vertices)} vértices, peso MST = {peso:.10f}")

    def caminos_minimos(self, codigo_inicial, info_aeropuertos):
        distancias = {v: float('inf') for v in self.grafo}
        distancias[codigo_inicial] = 0
        visitados = set()
        while len(visitados) < len(self.grafo):
            vertice_actual = min(
                (v for v in self.grafo if v not in visitados),
                key=lambda v: distancias[v],
                default=None
            )
            if vertice_actual is None or distancias[vertice_actual] == float('inf'):
                break
            visitados.add(vertice_actual)
            for vecino, peso in self.grafo[vertice_actual].items():
                nueva_distancia = distancias[vertice_actual] + peso
                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
        distancias_ordenadas = sorted(distancias.items(), key=lambda x: x[1], reverse=True)
        print(f"\nAeropuerto inicial: {codigo_inicial}")
        info_ini = info_aeropuertos.get(codigo_inicial, {})
        print(f"Nombre: {info_ini.get('Name', 'Desconocido')}")
        print(f"Ciudad: {info_ini.get('City', 'Desconocido')}")
        print(f"País: {info_ini.get('Country', 'Desconocido')}")
        print(f"Latitud: {info_ini.get('Latitude', 'N/A')}")
        print(f"Longitud: {info_ini.get('Longitude', 'N/A')}\n")
        print("10 aeropuertos con los caminos mínimos más largos:")
        contador = 0
        for codigo, distancia in distancias_ordenadas:
            if codigo != codigo_inicial and distancia < float('inf'):
                info = info_aeropuertos.get(codigo, {})
                print(f"\n{contador+1}. Código: {codigo}")
                print(f"   Nombre: {info.get('Name', 'Desconocido')}")
                print(f"   Ciudad: {info.get('City', 'Desconocido')}")
                print(f"   País: {info.get('Country', 'Desconocido')}")
                print(f"   Latitud: {info.get('Latitude', 'N/A')}")
                print(f"   Longitud: {info.get('Longitude', 'N/A')}")
                print(f"   Distancia total: {distancia:.10f} km")
                contador += 1
                if contador == 10:
                    break

    def camino_minimo_2(self, origen, destino, info_aeropuertos, coordenadas):
        distancias = {v: float('inf') for v in self.grafo}
        anteriores = {v: None for v in self.grafo}
        distancias[origen] = 0
        visitados = set()
        while len(visitados) < len(self.grafo):
            actual = min(
                (v for v in self.grafo if v not in visitados),
                key=lambda v: distancias[v],
                default=None
            )
            if actual is None or distancias[actual] == float('inf'):
                break
            visitados.add(actual)
            for vecino, peso in self.grafo[actual].items():
                nueva_dist = distancias[actual] + peso
                if nueva_dist < distancias[vecino]:
                    distancias[vecino] = nueva_dist
                    anteriores[vecino] = actual
        if distancias[destino] == float('inf'):
            print(f"No hay conexión entre {origen} y {destino}.")
            return
        camino = []
        actual = destino
        while actual is not None:
            camino.insert(0, actual)
            actual = anteriores[actual]
        print(f"\nCamino mínimo entre {origen} y {destino}:")
        print(f"Distancia total: {distancias[destino]:.10f} km\n")
        for i, codigo in enumerate(camino):
            info = info_aeropuertos.get(codigo, {})
            print(f"{i+1}. Código: {codigo}")
            print(f"   Nombre: {info.get('Name', 'Desconocido')}")
            print(f"   Ciudad: {info.get('City', 'Desconocido')}")
            print(f"   País: {info.get('Country', 'Desconocido')}")
            print(f"   Latitud: {info.get('Latitude', 'N/A')}")
            print(f"   Longitud: {info.get('Longitude', 'N/A')}\n")
        self._dibujar_camino_en_mapa(camino, coordenadas)

    def _dibujar_camino_en_mapa(self, camino, coordenadas):
        if not camino or len(camino) < 2:
            print("No hay camino suficiente para mostrar en el mapa.")
            return
        lat_centro, lon_centro = coordenadas[camino[0]]
        mapa = folium.Map(location=[lat_centro, lon_centro], zoom_start=3)
        puntos = []
        for codigo in camino:
            if codigo in coordenadas:
                lat, lon = coordenadas[codigo]
                puntos.append((lat, lon))
                folium.Marker(
                    location=[lat, lon],
                    popup=f"Aeropuerto {codigo}",
                    icon=folium.Icon(color='green', icon='plane', prefix='fa')
                ).add_to(mapa)
        folium.PolyLine(puntos, color='blue', weight=3, opacity=0.8).add_to(mapa)
        mapa.save("camino_minimo.html")
        print("Mapa del camino guardado como 'camino_minimo.html'.")

grafo = Grafo()
archivo_csv = "flights_final.csv"
coordenadas = {}
info_aeropuertos = {}
with open(archivo_csv, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for fila in reader:
        source_code = fila['Source Airport Code']
        dest_code = fila['Destination Airport Code']
        source_lat = float(fila['Source Airport Latitude'])
        source_lon = float(fila['Source Airport Longitude'])
        dest_lat = float(fila['Destination Airport Latitude'])
        dest_lon = float(fila['Destination Airport Longitude'])
        grafo.añadir_arista(source_code, dest_code,
                            distancia_geografica(source_lat, source_lon, dest_lat, dest_lon))
        coordenadas.setdefault(source_code, (source_lat, source_lon))
        coordenadas.setdefault(dest_code, (dest_lat, dest_lon))
        if source_code not in info_aeropuertos:
            info_aeropuertos[source_code] = {
                'Name': fila.get('Source Airport Name', ''),
                'City': fila.get('Source Airport City', ''),
                'Country': fila.get('Source Airport Country', ''),
                'Latitude': source_lat,
                'Longitude': source_lon
            }
        if dest_code not in info_aeropuertos:
            info_aeropuertos[dest_code] = {
                'Name': fila.get('Destination Airport Name', ''),
                'City': fila.get('Destination Airport City', ''),
                'Country': fila.get('Destination Airport Country', ''),
                'Latitude': dest_lat,
                'Longitude': dest_lon
            }

grafo.display()
grafo.draw_map(coordenadas)
grafo.contar_vertices()
grafo.exportar_gephi()
grafo.arbol_expansion_minima()
grafo.caminos_minimos("BAQ", info_aeropuertos)
grafo.camino_minimo_2("BAQ", "DME", info_aeropuertos, coordenadas)


