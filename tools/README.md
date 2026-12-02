# tools/ — validación contra HotSpot (J15)

Herramientas para repetir la validación de `docs/VALIDATION.md`. No forman parte del programa principal ni de sus 57 pruebas; tienen las suyas (`test_j15_tools.sh`).

| Archivo | Qué hace |
|---|---|
| `j15_tool.cpp` | Lee un benchmark y un `.flp`, asigna la potencia de J7 (semilla 1, 0,5–2 W/mm²) y: (`filled`) escribe el `.flp` y el `.ptrace` para HotSpot, con el die rellenado con bloques de 0 W; (`sweep`) calcula nuestras temperaturas por bloque con grilla 32 para cada par (`heatSinkH`, `packageR`); (`grids`) las calcula con grillas 8, 16, 32 y 64 para un par dado. |
| `j15_compare.py` | Compara nuestras temperaturas con las de HotSpot. `calibrate` elige el par (`heatSinkH`, `packageR`) con menor error medio conjunto; `grids` da la tabla de errores y tiempos por grilla. |
| `run_j15.sh` | Corre todo: floorplans de SA (ami33 y ami49, semillas 1 a 5), relleno, HotSpot y comparación. `calibrate` hace el barrido 2D; `validate <h> <r>` compara con valores fijos, sin barrido. |
| `test_j15_tools.sh` | Pruebas de estas herramientas, **sin HotSpot**: compila `j15_tool`, revisa el relleno de ami33 y ami49 con `check_filled.py`, la potencia (1,61 / 50,5 / 6,91 / 220,1 W), el modo `grids` y `j15_compare.py` con un caso de respuesta conocida (MAE 1,5 °C) |
| `check_filled.py` | Revisa un floorplan rellenado: bloques reales en su sitio, sin traslapes, die cubierto al 100 %, `.ptrace` coherente |

## Requisitos

- Linux o WSL (HotSpot no corre en Windows nativo), con `g++` y `python3` (solo biblioteca estándar).
- ThermoPlace compilado: `./build.sh`.
- HotSpot compilado en `~/HotSpot` (ver `docs/HOTSPOT.md`). Si está en otra carpeta: `export HOTSPOT_DIR=/ruta/a/HotSpot`.

## Pruebas (sin HotSpot)

```bash
./build.sh
bash tools/test_j15_tools.sh      # unos 5 segundos; termina con "tools tests: all PASS"
```

No hacen falta para el programa principal (sus 57 pruebas están en `tests/`), pero comprueban que lo que se le entrega a HotSpot es correcto: si el relleno dejara un hueco o moviera un bloque, la comparación de la Sección 4 no valdría.

## Uso

Desde la raíz del repositorio:

```bash
./build.sh
bash tools/run_j15.sh calibrate            # unos 3 minutos
bash tools/run_j15.sh grids 1.4e5 0.20     # tabla por grilla con los valores elegidos
bash tools/run_j15.sh validate 1.4e5 0.20  # floorplans + HotSpot + tabla, sin barrido
```

Variables de entorno opcionales:

| Variable | Qué cambia | Por defecto |
|---|---|---|
| `J15_OUT` | Carpeta de salida | `build/j15` |
| `POWER_MIN`, `POWER_MAX` | Rango de densidad de potencia, en W/mm² | 0,5 y 2 |
| `HOTSPOT_DIR` | Dónde está compilado HotSpot | `~/HotSpot` |

Por ejemplo, la prueba de potencia desigual de J17:

```bash
J15_OUT=build/j17 POWER_MIN=0.1 POWER_MAX=10 bash tools/run_j15.sh validate 1.4e5 0.20
```

Todo se escribe en `build/j15/`, o en `J15_OUT` (no se sube al repositorio): una carpeta `<bench>_s<semilla>` por floorplan, con el `.flp` del SA, el `.flp`/`.ptrace` con relleno, la salida de HotSpot (`j15_filled.steady`) y nuestros CSV.

## Por qué hace falta el relleno

HotSpot no acepta huecos en el floorplan, y nuestro modelo usa todo el outline como die (I13). `j15_tool` corta el die en franjas verticales en cada borde de bloque y convierte cada hueco de cada franja en un bloque de relleno de 0 W, hasta cubrir el 100 % del die. `exportHotSpotFLP` del programa principal escribe solo los bloques.
