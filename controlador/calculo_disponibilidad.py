from datetime import time

INTERVALO_MINUTOS = 20
CANTIDAD_ALTERNATIVAS = 3
ESPERA_MINIMA_MINUTOS = 10
ESPERA_MAXIMA_MINUTOS = 30
MINUTOS_POR_HORA = 60


class CalculoDisponibilidad:
    """
    Clase: CalculoDisponibilidad
    Descripción: Calcula en qué horas puede empezar un turno sin cruzarse con
    otro y sin salirse del horario laboral del barbero o peluquero. También
    dice qué horas están ocupadas, para mostrarlas de otro color.
    Los turnos se ofrecen cada 20 minutos (INTERVALO_MINUTOS) y, además, a la
    hora exacta en que termina otro turno, para no dejar huecos (por ejemplo,
    si un corte termina a las 8:40, se ofrece 8:40). Solo se ofrecen donde
    cabe completa la duración del servicio. No usa la base de datos: recibe
    las franjas de trabajo y los turnos ocupados ya consultados.

    Para hacer las cuentas, cada hora se convierte en "minutos desde la
    medianoche" (8:30 a. m. = 510). Así sumar y comparar es más sencillo.
    """

    def __init__(self, intervalo_minutos=INTERVALO_MINUTOS):
        self.__intervalo = intervalo_minutos

    def calcular_hora_fin(self, hora_inicio, duracion_minutos):
        """
        Devuelve la hora en que termina un turno. Ej.: 10:00 + 30 min = 10:30.
        """
        return self.__a_hora(self.__a_minutos(hora_inicio) + duracion_minutos)

    def se_cruzan(self, inicio_a, fin_a, inicio_b, fin_b):
        """
        Dos turnos se cruzan si uno empieza antes de que el otro termine,
        y al revés. Si uno termina justo cuando el otro empieza, NO se cruzan.
        """
        return inicio_a < fin_b and inicio_b < fin_a

    def estado_de_horarios(self, franjas, ocupados, duracion_minutos, hora_minima=None):
        """
        Recorre todas las horas posibles del día y dice cómo está cada una:
        - "libre": se puede reservar.
        - "ocupado": a esa hora ya hay un turno (se devuelve cuál, en "turno").
        - "sin_tiempo": está libre, pero el servicio no alcanza a terminar
          antes del siguiente turno, del almuerzo o del cierre.
        Parámetros:
        - franjas: [{"inicio": time, "fin": time}] horario laboral del día.
        - ocupados: [{"hora_inicio": time, "hora_fin": time, ...}] turnos ya tomados.
        - hora_minima: si la fecha es hoy, la hora actual; las horas que ya
          pasaron no se devuelven. None para fechas futuras.
        Devuelve [{"hora": time, "estado": texto, "turno": turno o None}],
        de menor a mayor.
        Costo: (cantidad de horas posibles) x (cantidad de turnos ocupados);
        en un día son pocas decenas, así que es inmediato.
        """
        horarios = []
        minimo = -1
        if hora_minima is not None:
            minimo = self.__a_minutos(hora_minima)

        for franja in franjas:
            inicio_franja = self.__a_minutos(franja["inicio"])
            fin_franja = self.__a_minutos(franja["fin"])

            for inicio in self.__horas_candidatas(inicio_franja, fin_franja, ocupados):
                if inicio > minimo:
                    fin = inicio + duracion_minutos
                    turno_a_esa_hora = self.__turno_que_contiene(inicio, ocupados)
                    if turno_a_esa_hora is not None:
                        estado = "ocupado"
                    elif fin > fin_franja or self.__choca_con_alguno(inicio, fin, ocupados):
                        estado = "sin_tiempo"
                    else:
                        estado = "libre"
                    horarios.append({
                        "hora": self.__a_hora(inicio),
                        "estado": estado,
                        "turno": turno_a_esa_hora
                    })

        return horarios

    def horarios_libres(self, franjas, ocupados, duracion_minutos, hora_minima=None):
        """
        Devuelve solo las horas de inicio que se pueden reservar, de menor a mayor.
        Usa estado_de_horarios y se queda con las que están "libre".
        """
        libres = []
        for horario in self.estado_de_horarios(franjas, ocupados, duracion_minutos, hora_minima):
            if horario["estado"] == "libre":
                libres.append(horario["hora"])
        return libres

    def minutos_de_espera(self, reserva, ocupados, franjas):
        """
        Cuántos minutos se espera a un cliente cuya reserva sigue Pendiente
        cuando llega su hora de inicio, antes de marcarla "No asistió".
        - Holgura: minutos libres entre el fin de esta reserva y lo siguiente
          (el próximo turno, o el fin de la franja: almuerzo o cierre). Es lo
          máximo que el cliente puede llegar tarde sin pisar a nadie.
        - Espera = la holgura, pero al menos ESPERA_MINIMA_MINUTOS (un pequeño
          margen aunque haya un turno seguido) y como mucho ESPERA_MAXIMA_MINUTOS.
        reserva y ocupados: {"id_reserva", "hora_inicio", "hora_fin"};
        franjas: horario laboral de ese día.
        """
        inicio = self.__a_minutos(reserva["hora_inicio"])
        fin = self.__a_minutos(reserva["hora_fin"])

        limite = fin
        for franja in franjas:
            inicio_franja = self.__a_minutos(franja["inicio"])
            fin_franja = self.__a_minutos(franja["fin"])
            if inicio_franja <= inicio < fin_franja:
                limite = fin_franja

        for turno in ocupados:
            if turno["id_reserva"] != reserva["id_reserva"]:
                inicio_turno = self.__a_minutos(turno["hora_inicio"])
                if fin <= inicio_turno < limite:
                    limite = inicio_turno

        holgura = max(0, limite - fin)
        return max(ESPERA_MINIMA_MINUTOS, min(holgura, ESPERA_MAXIMA_MINUTOS))

    def proponer_alternativas(self, libres, hora_pedida, cantidad=CANTIDAD_ALTERNATIVAS):
        """
        De las horas libres, elige las más cercanas a la hora que se pidió
        (antes o después) y las devuelve ordenadas de menor a mayor.
        """
        pedida = self.__a_minutos(hora_pedida)
        candidatas = []
        for hora in libres:
            candidatas.append(hora)

        elegidas = []
        while len(elegidas) < cantidad and len(candidatas) > 0:
            mas_cercana = candidatas[0]
            menor_distancia = abs(self.__a_minutos(mas_cercana) - pedida)
            for hora in candidatas:
                distancia = abs(self.__a_minutos(hora) - pedida)
                if distancia < menor_distancia:
                    mas_cercana = hora
                    menor_distancia = distancia
            elegidas.append(mas_cercana)
            candidatas.remove(mas_cercana)

        elegidas.sort()
        return elegidas

    def __horas_candidatas(self, inicio_franja, fin_franja, ocupados):
        """
        Horas en las que se podría empezar dentro de una franja: cada 20 minutos
        desde que empieza la franja, más las horas en que termina otro turno.
        Se devuelven ordenadas y sin repetir.
        """
        candidatas = []
        minuto = inicio_franja
        while minuto < fin_franja:
            candidatas.append(minuto)
            minuto = minuto + self.__intervalo

        for turno in ocupados:
            fin_turno = self.__a_minutos(turno["hora_fin"])
            if inicio_franja <= fin_turno < fin_franja and fin_turno not in candidatas:
                candidatas.append(fin_turno)

        candidatas.sort()
        return candidatas

    def __turno_que_contiene(self, minuto, ocupados):
        """
        Devuelve el turno que está en curso en ese minuto, o None.
        Un turno de 10:00 a 11:00 contiene 10:00 y 10:40, pero no 11:00.
        """
        for turno in ocupados:
            inicio_turno = self.__a_minutos(turno["hora_inicio"])
            fin_turno = self.__a_minutos(turno["hora_fin"])
            if inicio_turno <= minuto < fin_turno:
                return turno
        return None

    def __choca_con_alguno(self, inicio, fin, ocupados):
        for turno in ocupados:
            inicio_ocupado = self.__a_minutos(turno["hora_inicio"])
            fin_ocupado = self.__a_minutos(turno["hora_fin"])
            if self.se_cruzan(inicio, fin, inicio_ocupado, fin_ocupado):
                return True
        return False

    def __a_minutos(self, hora):
        return hora.hour * MINUTOS_POR_HORA + hora.minute

    def __a_hora(self, minutos):
        return time(minutos // MINUTOS_POR_HORA, minutos % MINUTOS_POR_HORA)
