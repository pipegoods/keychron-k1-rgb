# Diagnóstico RGB de Keychron para macOS

> [!WARNING]
> **Deja de usar v0.1.0.** [Actualización y recuperación](#recuperación). El teclado probado se identifica como K1-Keyboard por USB y Keychron K4 por Bluetooth. Tras escribir efectos dejó de responder al cambiar de modo. Restaurar la copia RGB original y apagar 10 segundos recuperó escritura y Bluetooth. Evita escribir efectos en este modelo hasta aclarar la causa.

SwiftBar muestra la conexión y los atajos físicos. Por USB puedes respaldar, consultar y restaurar la memoria. [Investigación del K4](K4.md).

## Instalación

Necesitas Git, Python 3.9 o superior y las herramientas de Apple que instala `xcode-select --install`. Conecta un solo teclado compatible por USB.

```sh
git clone https://github.com/pipegoods/keychron-k1-rgb.git
cd keychron-k1-rgb
./install.sh
export PATH="$HOME/.local/bin:$PATH"
k1-rgb init
k1-rgb status
```

La inicialización compara dos lecturas y guarda tu propio respaldo. Los cambios pueden persistir. No desconectes el teclado durante una escritura ni uses el respaldo de otro equipo. Si macOS bloquea el acceso, revisa Monitorización de entrada en Privacidad y seguridad. El permiso se extiende a la aplicación y sus complementos.

Si Karabiner tiene ocupado el teclado, puedes cerrarlo o ejecutar `k1-rgb --karabiner init`. Esta opción persiste y permite modificar temporalmente el perfil activo mientras se usa el USB. Evita editarlo simultáneamente. Consulta la [recuperación](README.md#recovery).

## Uso

Para instalar el menú pasa la carpeta de complementos de SwiftBar a `./install.sh`. Abre el icono del teclado para comprobar la conexión. La lectura USB se actualiza manualmente.

Los comandos de color, brillo, efectos y deshacer están bloqueados. Usa `k1-rgb restore` solo con el respaldo original de ese mismo teclado. Mantén el cable conectado hasta que termine la verificación.

## Recuperación

1. Deja de usar el menú y la CLI anteriores. Conserva el archivo original `~/.local/share/k1-rgb/baseline.bin`. Actualizar Git por sí solo no reemplaza el programa instalado. Desde main actualizado o v0.1.1 ejecuta otra vez `./install.sh` con la misma carpeta de SwiftBar si la usabas. Actualiza el menú.
2. Si puedes escribir y emparejar, evita restaurar. En caso contrario, conecta por USB únicamente el teclado afectado. Si falta su respaldo previo al fallo, detente y contacta a Keychron. Crear uno nuevo no recupera el original.
3. Ejecuta `k1-rgb restore` una vez y espera la verificación sin desconectar. Si falla, detente y solicita soporte. Si termina correctamente, apaga diez segundos y prueba USB y Bluetooth.
4. En el K4 afectado, la luz volvió tras restablecerlo de fábrica y emparejarlo de nuevo. Consulta el manual de tu versión porque el reinicio puede borrar ajustes y emparejamientos. La causa sigue en investigación.
