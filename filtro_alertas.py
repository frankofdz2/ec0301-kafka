from contextlib import closing
from comun import consumidor, productor, publica, registra

def main():
    with closing(productor()) as p, closing(consumidor("telemetria-bruta", "filtro-alertas")) as c:
        for evento in c:
            dato = evento.value
            if dato["temperatura"] > 30:
                publica(p, "alertas-criticas", dato)
                registra("REENVIADO alertas-criticas", dato)
            else:
                registra("DESCARTADO (<= 30 C)", dato)
            c.commit()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
