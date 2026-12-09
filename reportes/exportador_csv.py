import csv


def exportar(ruta, motor, consultas=()):
    """Escribe el balance, los pozos, las tuberías, los eventos y las consultas
    en un CSV separado por punto y coma."""
    with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
        w = csv.writer(archivo, delimiter=";")
        w.writerow(
            [
                "escenario",
                "intensidad_mm_h",
                "paso_s",
                "lluvia_s",
                "tiempo_s",
                "tipo",
                "id",
                "entrada_m3s",
                "salida_m3s",
                "reserva_m3",
                "transito_m3",
                "demanda_pct",
                "uso_pct",
                "generado_m3",
                "descargado_m3",
                "error_balance_m3",
                "evento",
            ]
        )
        base = [
            motor.escenario.nombre,
            motor.escenario.intensidad,
            motor.paso,
            motor.lluvia,
        ]
        for e in motor.historial:
            prefijo = base + [e.segundos]
            w.writerow(
                prefijo
                + [
                    "balance",
                    "",
                    "",
                    "",
                    e.reserva,
                    e.transito,
                    "",
                    "",
                    e.generado,
                    e.descargado,
                    e.error_balance,
                ]
            )
            for clave, p in e.pozos.items():
                w.writerow(prefijo + ["pozo", clave, p.entrada, p.salida, p.reserva])
            for clave, t in e.tubos.items():
                w.writerow(
                    prefijo
                    + [
                        "tubería",
                        clave,
                        "",
                        t.caudal,
                        "",
                        t.en_transito,
                        t.demanda_pct,
                        t.uso_pct,
                    ]
                )
            for clave, mensaje in e.eventos:
                w.writerow(prefijo + ["evento", clave] + [""] * 9 + [mensaje])
        for seg, tipo, clave in consultas:
            w.writerow(base + [seg, "consulta", clave] + [""] * 9 + [f"Clic en {tipo}"])
