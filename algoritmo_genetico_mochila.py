"""Demostracion paso a paso de un algoritmo genetico para el problema de la mochila."""

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Objeto:
    nombre: str
    peso: int
    valor: int


OBJETOS = (
    Objeto("Laptop", 3, 9),
    Objeto("Camara", 2, 7),
    Objeto("Agua", 2, 5),
    Objeto("Comida", 1, 4),
    Objeto("Chaqueta", 2, 6),
    Objeto("Botiquin", 1, 5),
    Objeto("Linterna", 1, 3),
)
CAPACIDAD = 8
TAMANO_POBLACION = 8
GENERACIONES = 12
PROBABILIDAD_MUTACION = 0.10
SEMILLA = 4

Cromosoma = tuple[int, ...]


def peso_total(cromosoma: Cromosoma) -> int:
    return sum(bit * objeto.peso for bit, objeto in zip(cromosoma, OBJETOS))


def valor_total(cromosoma: Cromosoma) -> int:
    return sum(bit * objeto.valor for bit, objeto in zip(cromosoma, OBJETOS))


def aptitud(cromosoma: Cromosoma) -> int:
    """Las soluciones que exceden la capacidad reciben aptitud cero."""
    return valor_total(cromosoma) if peso_total(cromosoma) <= CAPACIDAD else 0


def clave_orden(cromosoma: Cromosoma) -> tuple[bool, int, int]:
    return (
        peso_total(cromosoma) <= CAPACIDAD,
        aptitud(cromosoma),
        -peso_total(cromosoma),
    )


def objetos_elegidos(cromosoma: Cromosoma) -> str:
    nombres = [
        objeto.nombre
        for bit, objeto in zip(cromosoma, OBJETOS)
        if bit
    ]
    return ", ".join(nombres) if nombres else "Ninguno"


def mostrar_individuo(indice: int, cromosoma: Cromosoma) -> None:
    estado = "factible" if peso_total(cromosoma) <= CAPACIDAD else "excede capacidad"
    print(
        f"  {indice:>2}. {list(cromosoma)} "
        f"| peso={peso_total(cromosoma):>2}/{CAPACIDAD} "
        f"| valor={valor_total(cromosoma):>2} "
        f"| aptitud={aptitud(cromosoma):>2} "
        f"| {estado}"
    )
    print(f"      Objetos: {objetos_elegidos(cromosoma)}")


def ordenar_poblacion(poblacion: list[Cromosoma]) -> list[Cromosoma]:
    return sorted(poblacion, key=clave_orden, reverse=True)


def seleccionar(poblacion: list[Cromosoma], rng: random.Random) -> Cromosoma:
    participantes = rng.sample(poblacion, k=3)
    return max(participantes, key=clave_orden)


def mutar(cromosoma: Cromosoma, rng: random.Random) -> Cromosoma:
    genes = list(cromosoma)
    cambios = []
    for posicion, gen in enumerate(genes):
        if rng.random() < PROBABILIDAD_MUTACION:
            genes[posicion] = 1 - gen
            cambios.append(
                f"{OBJETOS[posicion].nombre}: {gen}->{genes[posicion]}"
            )

    if cambios:
        print(f"      Mutacion: {', '.join(cambios)}")
    else:
        print("      Mutacion: no se modifico ningun gen")
    return tuple(genes)


def mostrar_poblacion(numero_generacion: int, poblacion: list[Cromosoma]) -> None:
    print(f"\n{'=' * 18} GENERACION {numero_generacion} {'=' * 18}")
    print("Cromosoma [0/1] en el orden de objetos; 1=llevar, 0=dejar.")
    for indice, cromosoma in enumerate(ordenar_poblacion(poblacion), start=1):
        mostrar_individuo(indice, cromosoma)


def crear_siguiente_generacion(
    poblacion: list[Cromosoma], rng: random.Random
) -> list[Cromosoma]:
    ordenada = ordenar_poblacion(poblacion)
    elite = ordenada[0]
    siguiente = [elite]

    print("\n--- Construccion de la siguiente generacion ---")
    print(
        f"Elitismo: se conserva sin cambios {list(elite)} "
        f"(valor={valor_total(elite)}, peso={peso_total(elite)})."
    )

    numero_cruce = 1
    while len(siguiente) < TAMANO_POBLACION:
        padre_a = seleccionar(poblacion, rng)
        padre_b = seleccionar(poblacion, rng)
        print(f"\nCruce {numero_cruce}: seleccion por torneo (3 candidatos).")
        print(
            f"  Padre A: {list(padre_a)} | aptitud={aptitud(padre_a)} "
            f"| {objetos_elegidos(padre_a)}"
        )
        print(
            f"  Padre B: {list(padre_b)} | aptitud={aptitud(padre_b)} "
            f"| {objetos_elegidos(padre_b)}"
        )

        punto = rng.randint(1, len(OBJETOS) - 1)
        hijo_a = padre_a[:punto] + padre_b[punto:]
        hijo_b = padre_b[:punto] + padre_a[punto:]
        print(
            f"  Cruce de un punto despues del gen {punto}: "
            f"{list(padre_a[:punto])} + {list(padre_b[punto:])}"
        )
        print(f"  Hijo A antes de mutar: {list(hijo_a)}")
        hijo_a = mutar(hijo_a, rng)
        mostrar_individuo(len(siguiente) + 1, hijo_a)
        siguiente.append(hijo_a)

        if len(siguiente) < TAMANO_POBLACION:
            print(
                f"  Cruce inverso: {list(padre_b[:punto])} "
                f"+ {list(padre_a[punto:])}"
            )
            print(f"  Hijo B antes de mutar: {list(hijo_b)}")
            hijo_b = mutar(hijo_b, rng)
            mostrar_individuo(len(siguiente) + 1, hijo_b)
            siguiente.append(hijo_b)
        numero_cruce += 1

    print("\nNueva poblacion ordenada por aptitud:")
    siguiente_ordenada = ordenar_poblacion(siguiente)
    for indice, cromosoma in enumerate(siguiente_ordenada, start=1):
        mostrar_individuo(indice, cromosoma)
    return siguiente


def ejecutar() -> None:
    rng = random.Random(SEMILLA)
    cromosoma_vacio = tuple(0 for _ in OBJETOS)
    poblacion = [cromosoma_vacio] + [
        tuple(rng.randint(0, 1) for _ in OBJETOS)
        for _ in range(TAMANO_POBLACION - 1)
    ]

    print("ALGORITMO GENETICO: PROBLEMA DE LA MOCHILA")
    print(f"Capacidad maxima: {CAPACIDAD} kg")
    print("Objetos (el orden corresponde a las posiciones del cromosoma):")
    for posicion, objeto in enumerate(OBJETOS):
        print(
            f"  {posicion}: {objeto.nombre:<9} "
            f"peso={objeto.peso} kg, valor={objeto.valor}"
        )
    print(
        "\nAptitud = valor total si el peso no supera la capacidad; "
        "de lo contrario, aptitud cero."
    )

    for generacion in range(GENERACIONES + 1):
        mostrar_poblacion(generacion, poblacion)
        if generacion == GENERACIONES:
            break
        input(
            f"\n[PAUSA] Presiona Enter para construir la generacion "
            f"{generacion + 1}..."
        )
        poblacion = crear_siguiente_generacion(poblacion, rng)

    mejor = ordenar_poblacion(poblacion)[0]
    print("\n=== MEJOR SOLUCION ENCONTRADA ===")
    mostrar_individuo(1, mejor)
    print(
        "\nEl algoritmo genetico es una busqueda heuristica: "
        "la mejor solucion encontrada no garantiza ser el optimo global."
    )


if __name__ == "__main__":
    ejecutar()
