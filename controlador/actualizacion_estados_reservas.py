from datetime import datetime, timedelta

from controlador.calculo_disponibilidad import CalculoDisponibilidad


class ActualizacionEstadosReservas:
    """
    Clase: ActualizacionEstadosReservas
    Descripción: Cambia solo, según la hora, el estado de las reservas:
    - Confirmada -> En proceso, al llegar la hora de inicio.
    - Confirmada o En proceso -> Finalizada, al llegar la hora de fin.
    - Pendiente -> No asistió, si llegó la hora de inicio, nadie la confirmó
      y ya pasó el tiempo de espera (lo calcula CalculoDisponibilidad).
    El programa la llama al abrir y cada minuto. Si el programa estuvo
    cerrado, al abrirlo pone al día todo lo que pasó mientras tanto.
    Se puede llamar las veces que sea (desde varios computadores): si ya
    no hay nada que cambiar, no cambia nada.
    """

    def __init__(self, modelo, reloj=None):
        self.modelo = modelo
        self.__reloj = reloj
        self.__calculo = CalculoDisponibilidad()

    def actualizar(self):
        """
        Revisa y cambia los estados. Devuelve cuántas reservas cambiaron
        de cada tipo. Si MySQL está apagado, lanza ConnectionError.
        """
        ahora = self.__ahora()
        cambios = self.modelo.avanzar_confirmadas(ahora)

        no_asistio = 0
        agendas = {}
        for pendiente in self.modelo.listar_pendientes_iniciadas(ahora):
            clave = (pendiente["id_responsable"], pendiente["fecha"])
            if clave not in agendas:
                agendas[clave] = {
                    "franjas": self.modelo.obtener_horario(
                        pendiente["id_responsable"], pendiente["fecha"].isoweekday()
                    ),
                    "ocupados": self.modelo.listar_reservas_del_dia(
                        pendiente["id_responsable"], pendiente["fecha"]
                    )
                }
            agenda = agendas[clave]
            if ahora >= self.limite_de_espera(pendiente, agenda["ocupados"], agenda["franjas"]):
                if self.modelo.marcar_no_asistio(pendiente["id_reserva"]):
                    no_asistio = no_asistio + 1

        return {
            "en_proceso": cambios["en_proceso"],
            "finalizadas": cambios["finalizadas"],
            "no_asistio": no_asistio
        }

    def limite_de_espera(self, pendiente, ocupados, franjas):
        """
        Fecha y hora hasta la que se espera al cliente de una reserva pendiente.
        """
        espera = self.__calculo.minutos_de_espera(pendiente, ocupados, franjas)
        inicio = datetime.combine(pendiente["fecha"], pendiente["hora_inicio"])
        return inicio + timedelta(minutes=espera)

    def __ahora(self):
        if self.__reloj is not None:
            return self.__reloj()
        return datetime.now()
