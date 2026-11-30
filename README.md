# ProyectoCaso5 - Gestor de respaldos con rotación
Proyecto de Gestor de respaldos con rotación para asignatura de Programación para Sistemas abiertos I, UTH.

    Grupo #5: Alessandra Cortes, Diego Carrasco y Jeancarlo Murillo.

## ¿Que problema resuelve?

Una agencia digital aloja los sitios web de sus clientes en servidores Linux y perdió una semana de trabajo porque sus respaldos se hacían a mano. Un respaldo manual depende de que alguien se acuerde de hacerlo, de copiar la carpeta correcta y de saber después cuál es la copia más reciente y si realmente sirve.

Este programa resuelve el problema de los respaldos manuales: permite configurar trabajos, ejecutarlos, rotar copias antiguas, verificarlas y restaurarlas.

Para lograrlo, cada trabajo preconfigurado genera archivos **.tar.gz** identificados con fecha y hora, mientras que la rotación automática elimina las versiones más antiguas según el límite establecido por el usuario. Asimismo, el sistema registra un historial detallado de cada ejecución, comprueba la integridad de los paquetes y exige confirmación antes de extraer archivos en una carpeta de destino.

Por último, el programa tambien puede ejecutarse sin interfaz, programar con cron, comprobar el espacio libre en el destino antes de iniciar mediante shutil.disk_usage() y soportar respaldos incrementales.

## ¿Como instalar y arrancar?
1. Descargar el archivo .zip del repositorio de Github.
2. Descomprimir el archivo y copiar la ruta de acceso de la carpeta.
3. Con el servidor de Ubuntu encendido, enviar por medio de SSH la carpeta con ayuda del comando "SCP" visto en clase.
![captura powershell con scp](capturas_readme/Capture1.jpg)

4.Verificar en la VM que el archivo fue recibido exitosamente.
![captura archivo recibito en ubuntu](capturas_readme/Capture2.jpg)

5. Verificar en la terminal de Ubuntu Server que se tienen todos los requerimientos instalados para ejecutar el proyecto

    ```bash
    pip install -r requirements.txt
    bash scripts/crear_datos_prueba.sh      # para crear las carpetas de prueba
    python3 main.py     # tambien se puede con ./run.sh pero hay que darle permisos (chmod)  
    ```
![ejecucion_main.py](capturas_readme/Capture3.jpg)
## Como usar el Gestor de respaldos
Desde el menú principal se configuran los trabajos, se ejecutan respaldos, se administran las copias y se consulta el historial.

![menu_principal](capturas_readme/Capture4.jpg)

### > Configurar trabajos de respaldo
Un trabajo define qué carpeta respaldar (origen), dónde guardar las copias (destino) y cuántas copias conservar. Al ingresar, podremos ver una lista con los trabajos existentes o la opción de agregar uno nuevo.

![configurar_trabajos_1](capturas_readme/Capture5.jpg)

Al crear un nuevo trabajo de respaldo, debemos ingresar el nombre, ruta de origen, ruta de destino y número de copias que deseemos mantener de este.

![configurar_trabajos_2](capturas_readme/Capture6.jpg)

Se puede observar el nuevo respaldo en la siguiente captura:

![configurar_trabajos_3](capturas_readme/Capture7.jpg)

### > Ejecutar respaldo

Se nos mostrara una lista con los trabajos agregados, nos permite elegir cuál de los trabajos configurados se va a respaldar.

![ejecutar_respaldo_1](capturas_readme/Capture9.jpg)

Al terminar el respaldo, podremos ver el resulatdo de este: nos informa si terminó bien, el nombre del `.tar.gz` con su fecha, el espacio libre del destino, la duración, el tamaño y el código de salida de `tar` (0 significa éxito). Al terminar se aplica la rotación y se eliminan las copias más antiguas si hay más de las indicadas.

![ejecutar_respaldo_2](capturas_readme/Capture10.jpg)

Al volver a la terminal de ubuntu, podemos buscar el nombre del respaldo que acabamos de crear, con el comando `ls -lh` y la `ruta` podemos ver las propiedades. Y con el comando `tar -tzf` y la `ruta` podemos ver el contenido.

![ejecutar_respaldo_3](capturas_readme/Capture19.jpg)

**DURANTE LA PRUEBA:** Volvimos a ejecutar el respaldo más veces (en este caso la prueba fue de 5 veces). Podemos observar que, como le indicamos que solo se conservaran 3 copias, los respaldos más antiguos se eliminaron y solo se conservaron estos tres:

![ejecutar_respaldo_4](capturas_readme/Capture20.jpg)

### > Listar, verificar y restaurar respaldos

Se nos mostrara una lista con los trabajos agregados.

![Listar_verificar_restaurar_1](capturas_readme/Capture12.jpg)

Al ingresar en uno podremos ver la lista de copias: muestra la fecha, el tamaño y el nombre de cada respaldo, de la más reciente a la más antigua.

![Listar_verificar_restaurar_2](capturas_readme/Capture13.jpg)

Al seleccionar un respaldo, tendremos dos opciones: nos permite verificar su integridad o restaurarlo en otra carpeta.

![Listar_verificar_restaurar_3](capturas_readme/Capture14.jpg)

Verificar la integridad de los respaldos es fundamental para comprobar si un archivo está dañado o requiere un nuevo respaldo sin salir a la terminal ni buscarlo manualmente. Este proceso valida con `tar -tzf` que el archivo esté íntegro antes de necesitarlo.

![Listar_verificar_restaurar_4](capturas_readme/Capture15.jpg)

Si, por otro lado, se necesita restaurar en una carpeta, el sistema solicita una carpeta de destino y pide confirmación antes de extraer los archivos

![Listar_verificar_restaurar_5](capturas_readme/Capture16.jpg)

### > Historial de ejecuciones

Aqui se registra cada ejecución con fecha, trabajo, duración, tamaño, resultado y código de tar, nos permite comprobar que los respaldos corrieron bien.

![historial_ejecuciones](capturas_readme/Capture18.jpg)

## Modo sin interfaz y cron
```bash
Comandos de ejemplo:

python3 respaldos.py --ejecutar todos       # respalda todos los trabajos
python3 respaldos.py --ejecutar web     # respalda solo web
python3 respaldos.py --ejecutar web --incremental       # solo archivos modificados desde el último respaldo
```
![modo_sin_interfaz](capturas_readme/Capture23.jpg)
```bash
0 2 * * * cd /ruta/respaldos && .venv/bin/python respaldos.py --ejecutar web        # respaldos programados con cron
```
![cron_1](capturas_readme/Capture24.jpg)

![cron_2](capturas_readme/Capture25.jpg)

## Calidad y pruebas
    ruff check .

![ruff_check](capturas_readme/Capture21.jpg)

    pytest para la lógica del programa, no para la interfaz.

![pytest](capturas_readme/Capture22.jpg)
