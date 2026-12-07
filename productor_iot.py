from contextlib import closing
from time import sleep
from comun import lectura, opciones, productor, publica, registra

def main():
    n = opciones().cantidad
    i = 0
    with closing(productor()) as p:
        while not n or i < n:
            dato = lectura()
            publica(p, "telemetria-iot", dato)
            registra("PUBLICADO telemetria-iot", dato)
            i += 1
            if not n or i < n:
                sleep(2)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
