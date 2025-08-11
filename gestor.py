# gestor.py

from bd.bd import BaseDeDatos

class Gestor:
    def __init__(self):
        self.bds = {}      # { nombre_bd: BaseDeDatos }
        self.activa = None # nombre de la BD seleccionada

    def crear_bd(self, nombre):
        if nombre and nombre not in self.bds:
            self.bds[nombre] = BaseDeDatos(nombre)
            self.activa = nombre
            return True
        return False

    def seleccionar_bd(self, nombre):
        if nombre in self.bds:
            self.activa = nombre
            return True
        return False

    def borrar_bd(self, nombre):
        if nombre in self.bds:
            del self.bds[nombre]
            if self.activa == nombre:
                self.activa = None
            return True
        return False

    @property
    def bd_actual(self):
        return self.bds.get(self.activa)
