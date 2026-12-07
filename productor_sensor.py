from contextlib import closing
from time import sleep
from comun import ahora, lectura, opciones, productor, publica, registra

def main():
    n = opciones().cantidad
    i = 0
    with closing(productor()) as p:
        while not n or i < n:
            dato = {**lectura(), "timestamp": ahora()}
            publica(p, "telemetria-bruta", dato)
            registra("PUBLICADO telemetria-bruta", dato)
            i += 1
            if not n or i < n:
                sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
