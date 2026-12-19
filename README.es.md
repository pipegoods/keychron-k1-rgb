# Keychron K1 RGB para macOS

Controla el color, brillo y efectos del teclado completo desde Terminal o SwiftBar. Proyecto independiente y experimental. Probado en un K1 RGB por USB con nombre `K1-Keyboard`, identificador `05ac:024f` y versión HID 278. [Compatibilidad exacta](README.md#check-your-keyboard).

## Instalación

Necesitas Git, Python 3.9 o superior y las herramientas de Apple que instala `xcode-select --install`. Conecta un solo K1 por USB.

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

```sh
k1-rgb color rojo
k1-rgb color '#00ff00'
k1-rgb brightness 80
k1-rgb effect 7 ff0000 0 15 7 0
```

Para el menú, elige una carpeta de complementos en SwiftBar y pasa esa carpeta a `./install.sh`. Por ejemplo, `./install.sh "$HOME/SwiftBar"` si es la que elegiste. Abre el icono del teclado y consulta la [guía de efectos](src/GUIA.txt).

Se confirmaron visualmente rojo y verde fijos y respiración roja. Las demás combinaciones son experimentales. Usa `k1-rgb undo` para deshacer o `k1-rgb restore` para recuperar el respaldo inicial. Si queda oscuro, sube el brillo con F6. El programa no modifica el firmware.
