import random
import pandas as pd

# --- PASO 1: DATOS REALES (PINK WARRIORS) ---
csv_data = """ID,Nombre,Posicion,Rating_Ofensivo,Rating_Defensivo,Resistencia
1,Paulina "El Muro" S.,Portero,10,92,70
2,Mili L.,Defensa,55,78,88
3,Chelita R.,Defensa,30,85,75
4,Belém G.,Defensa,35,87,72
5,Lidia P.,Defensa,58,76,90
6,Milagros "Capi" T.,Medio,60,82,95
7,Aracely M.,Medio,75,70,92
8,Mariana V.,Medio,82,45,85
9,Joselin,Delantero,88,30,84
10,Lilia "Tanque",Delantero,91,25,78
11,Danny O.,Delantero,86,35,82
12,Suplente Def 1,Defensa,40,80,90
13,Suplente Del 1,Delantero,85,30,88
14,Suplente Med 1,Medio,70,60,85
"""

with open('pink_warriors.csv', 'w', encoding='utf-8') as f:
    f.write(csv_data)
print("Datos cargados.\n")

# --- PASO 2: CLASES ---

class Jugador:
    def __init__(self, nombre, posicion, r_of, r_def, resistencia):
        self.nombre = nombre
        self.posicion = posicion
        self.rating_ofensivo = int(r_of)
        self.rating_defensivo = int(r_def)
        self.fatiga = int(resistencia) 

class Equipo:
    def __init__(self, nombre, archivo_csv):
        self.nombre = nombre
        self.titulares = []
        self.banca = []
        self.cambios_restantes = 5
        self.cargar_jugadores(archivo_csv)

    def cargar_jugadores(self, archivo):
        df = pd.read_csv(archivo, encoding='utf-8')
        for i, row in df.iterrows():
            j = Jugador(row['Nombre'], row['Posicion'], 
                        row['Rating_Ofensivo'], row['Rating_Defensivo'], 
                        row['Resistencia'])
            if len(self.titulares) < 11:
                self.titulares.append(j)
            else:
                self.banca.append(j)

    def promedio_ofensivo(self):
        if not self.titulares: return 0
        total = 0
        for j in self.titulares:
            #El cansancio baja el rendimiento real
            factor_cansancio = j.fatiga / 100
            total += j.rating_ofensivo * factor_cansancio
        return total / len(self.titulares)

    def realizar_sustitucion_inteligente(self, marcador_favor, marcador_contra):
        if self.cambios_restantes <= 0 or len(self.banca) == 0:
            return

        estoy_perdiendo = marcador_contra > marcador_favor
        
        # ESTRATEGIA DINÁMICA
        if estoy_perdiendo:
            posicion_prioridad = "Delantero"
            estrategia = "Ofensiva (¡A EMPATAR!)"
        else:
            posicion_prioridad = "Defensa"
            estrategia = "Defensiva (Cuidar energía)"

        candidatos = [j for j in self.banca if j.posicion == posicion_prioridad]
        if not candidatos: # Si no hay de la posición ideal, buscar Medios
            candidatos = [j for j in self.banca if j.posicion == "Medio"]

        if candidatos:
            # Elegir al mejor suplente disponible
            if estoy_perdiendo:
                entra = max(candidatos, key=lambda x: x.rating_ofensivo)
            else:
                entra = max(candidatos, key=lambda x: x.rating_defensivo)
            
            # Sale la titular más cansada
            sale = min(self.titulares, key=lambda x: x.fatiga)
            
            self.titulares.remove(sale)
            self.titulares.append(entra)
            self.banca.remove(entra)
            self.cambios_restantes -= 1
            
            print(f"CAMBIO TÁCTICO al min {90 - sale.fatiga + 10} aprox:") # Estimado
            print(f"Estrategia: {estrategia}")
            print(f"Sale: {sale.nombre} (Fatiga crítica: {sale.fatiga:.1f})")
            print(f"Entra: {entra.nombre} (Fresco)")

class Partido:
    def __init__(self, eq_local, eq_visitante):
        self.local = eq_local
        self.visitante = eq_visitante
        self.minuto = 0
        self.marcador = {"Local": 0, "Visitante": 0}

    def simular(self):
        print(f"INICIO: {self.local.nombre} vs {self.visitante.nombre}")
        print("-" * 50)
        
        while self.minuto <= 90:
            # A. GATILLOS (TRIGGER)
            for j in self.local.titulares:
                if j.fatiga < 60: 
                    self.local.realizar_sustitucion_inteligente(self.marcador["Local"], self.marcador["Visitante"])
                    break 

            # B. PROBABILIDAD DE GOL
            fuerza_ataque_real = self.local.promedio_ofensivo()

            # CAMBIO: Umbral bajado a 50 porque la fuerza real es ~48
            factor_suerte = random.randint(-15, 25) 
            
            # Fórmula: (Fuerza Real 48) + (Suerte hasta 25) = 73. 
            if (fuerza_ataque_real + factor_suerte) > 70:
                print(f"¡GOLAAAAAZO DE {self.local.nombre}! - Minuto {self.minuto}")
                print(f"(Fuerza: {fuerza_ataque_real:.1f} + Suerte: {factor_suerte})")
                self.marcador["Local"] += 1
            
            # C. DESGASTE
            for j in self.local.titulares:
                j.fatiga -= 0.6 # modificsamos un poco el desgaste para que aguanten más realista
                
            self.minuto += 1
        
        print("-" * 50)
        print(f"FINAL: {self.local.nombre} {self.marcador['Local']} - {self.marcador['Visitante']} Rival")

# --- EJECUCIÓN ---
equipo_pink = Equipo("Pink Warriors", "pink_warriors.csv")
equipo_rival = Equipo("Rival FC", "pink_warriors.csv")

partido = Partido(equipo_pink, equipo_rival)
partido.simular()