class Categoria:
    def __init__(self, codigoC=None, nombre=''):
        self.codigoC = codigoC
        self.nombre = nombre
        
    def __str__(self):
        # Mostramos primero el nombre para que sea lo primero que vea el usuario
        return f"ID: {self.codigoC} (Nombre: {self.nombre})"

class EsenciaBase:
    """Clase padre actualizada para manejar el nombre de la categoría"""
    def __init__(self, nombre, categoria, envase, tara, total, id=None):
        self.id = id
        self.nombre = nombre
        self.categoria = categoria  # Ahora recibimos el texto (Dama, Caballero, etc.)
        self.envase = envase 
        self.tara = tara
        self.total = total
    
    def __str__(self):
        return f"Nombre: {self.nombre} | Categoría: {self.categoria} | Envase: {self.envase}g | Tara: {self.tara}g | Total: {self.total}g"

class EsenciaAlmacen(EsenciaBase):
    def __init__(self, nombre, categoria, envase, tara, total, id=None):
        super().__init__(nombre, categoria, envase, tara, total, id)
        
    def __str__(self):
        return f"[ALMACÉN] {self.nombre} ({self.categoria}) | Envase: {self.envase}g | Tara: {self.tara}g | Total: {self.total}g"

class EsenciaVitrina(EsenciaBase):
    def __init__(self, nombre, categoria, envase, tara, total, id=None):
        super().__init__(nombre, categoria, envase, tara, total, id)
        
    def __str__(self):
        return f"[VITRINA] {self.nombre} ({self.categoria}) | Envase: {self.envase}g | Tara: {self.tara}g | Total: {self.total}g"

class EsenciaSalida:
    """Clase para manejar los esencias en el ticket de salida con nombre de categoría"""
    def __init__(self,id_detalle,id_salidas, nombre, categoria, envase, tara):
        self.id_detall=id_detalle
        self.id_salidas=id_salidas
        self.nombre = nombre
        self.categoria = categoria # Texto descriptivo
        self.envase = envase 
        self.tara = tara
        
    def __str__(self):
        return f"Saliendo: {self.nombre} | Categoría: {self.categoria} | Retiro: {self.envase}g | Tara nueva: {self.tara}g"

class Perdida:
    def __init__(self, nombre, categoria, inicial, fisico, merma):
        self.nombre = nombre
        self.categoria = categoria # Aquí recibimos el texto (Dama, Caballero, etc.)
        self.inicial = inicial
        self.fisico = fisico
        self.merma = merma

    def __str__(self):
        return f"Producto: {self.nombre} | Merma: {self.merma}g (Físico: {self.fisico}g)"

class CorteHistorial:
    def __init__(self, id_corte, fecha):
        self.id_corte = id_corte
        self.fecha = fecha

    def __str__(self):
        return f"Corte #{self.id_corte} - Fecha: {self.fecha}"