class Tabla:
    def __init__(self, nombre, campos):
        self.nombre = nombre
        self.campos = campos       # [(col, tipo), …]
        self.datos = []            # [ {col: valor,…}, … ]

    def agregar_columna(self, nombre, tipo):
        self.campos.append((nombre, tipo))
        for fila in self.datos:
            fila[nombre] = None

    def eliminar_columna(self, nombre):
        self.campos = [(n, t) for n, t in self.campos if n != nombre]
        for fila in self.datos:
            fila.pop(nombre, None)

    def insertar(self, valores):
        self.datos.append({n: valores.get(n) for n, _ in self.campos})

    def modificar(self, indice, valores):
        if 0 <= indice < len(self.datos):
            for n, v in valores.items():
                if n in self.datos[indice]:
                    self.datos[indice][n] = v

    def eliminar(self, indice):
        if 0 <= indice < len(self.datos):
            self.datos.pop(indice)


class BaseDeDatos:
    def __init__(self, nombre):
        self.nombre = nombre
        self.tablas = {}  # { nombre_tabla: Tabla }

    def crear_tabla(self, nombre, campos):
        if nombre not in self.tablas:
            self.tablas[nombre] = Tabla(nombre, campos)

    def borrar_tabla(self, nombre):
        self.tablas.pop(nombre, None)
