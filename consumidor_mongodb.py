from contextlib import closing
from comun import consumidor, mongo, persiste, registra

def main():
    with mongo() as m, closing(consumidor("alertas-criticas", "persistencia-alertas")) as c:
        for evento in c:
            dato = evento.value
            persiste(m, "alertas_temperatura", evento, dato)
            c.commit()
            registra("GUARDADO alertas_temperatura", dato)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
