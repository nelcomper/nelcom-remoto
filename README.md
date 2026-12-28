# Nelcom, soporte remoto

Versión de [RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5 con la marca de
[NELCOM Technical Support](https://nelcomtech.com/). No es un producto oficial de RustDesk.

**[Descargar Nelcom para Windows](https://github.com/nelcomper/nelcom-remoto/releases/latest/download/Nelcom-Remoto.exe)**

- `config.json`: nombre, contacto y, más adelante, servidor propio.
- `marca/`: logo e íconos.
- `aplicar.py` y `contacto.dart`: los cambios que se hacen al código de RustDesk.
- `.github/workflows/windows.yml`: fabrica el programa para Windows.

Para fabricarlo: pestaña **Actions**, "Fabricar Nelcom para Windows", **Run workflow**.
Al terminar, el programa se descarga desde la sección **Artifacts** de esa ejecución.

El código fuente completo es el de RustDesk en el commit indicado en `windows.yml`, más
los cambios de este repositorio. Licencia: AGPL-3.0, la misma de RustDesk (ver `LICENSE`).
