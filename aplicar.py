#!/usr/bin/env python3
"""Aplica la marca Nelcom sobre una copia del código de RustDesk.

Uso: python3 aplicar.py CARPETA_RUSTDESK --codigo URL_DEL_CODIGO_FUENTE
Requiere Pillow. Si RustDesk cambia y un reemplazo ya no encaja, se detiene.
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent


def reemplazar(ruta, viejo, nuevo, veces=1):
    texto = ruta.read_bytes().decode("utf-8")
    if "\r\n" in texto:
        viejo, nuevo = (t.replace("\n", "\r\n") for t in (viejo, nuevo))
    hallados = texto.count(viejo)
    if hallados != veces:
        raise SystemExit(f"{ruta}: esperaba {veces} coincidencia(s) y hay {hallados}: {viejo!r}")
    ruta.write_bytes(texto.replace(viejo, nuevo).encode("utf-8"))


def dart(valor):
    return json.dumps(valor, ensure_ascii=False).replace("$", r"\$")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("rustdesk", type=Path)
    p.add_argument("--codigo", required=True)
    a = p.parse_args()
    r = a.rustdesk.resolve()
    c = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
    nombre = c["nombre"]
    if not re.fullmatch(r"[A-Za-z0-9]+", nombre):
        raise SystemExit("El nombre solo puede llevar letras y números, sin espacios.")
    if bool(c["servidor"]) != bool(c["clave_publica"]):
        raise SystemExit("Completa servidor y clave_publica juntos, o deja ambos vacíos.")

    # Nombre del programa y servidor
    cfg = r / "libs/hbb_common/src/config.rs"
    reemplazar(cfg, 'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
               f'APP_NAME: RwLock<String> = RwLock::new("{nombre}".to_owned())')
    if c["servidor"]:
        reemplazar(cfg, '&["rs-ny.rustdesk.com"]', f'&[{json.dumps(c["servidor"])}]')
        reemplazar(cfg, 'RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="',
                   f'RS_PUB_KEY: &str = {json.dumps(c["clave_publica"])}')

    # Propiedades del .exe (se conserva el copyright de RustDesk)
    for f in ("Cargo.toml", "libs/portable/Cargo.toml"):
        reemplazar(r / f, 'ProductName = "RustDesk"', f'ProductName = "{nombre}"')
        reemplazar(r / f, 'FileDescription = "RustDesk Remote Desktop"',
                   f'FileDescription = "{c["descripcion"]}"')
        reemplazar(r / f, 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{nombre}.exe"')
    rc = r / "flutter/windows/runner/Runner.rc"
    reemplazar(rc, '"ProductName", "RustDesk"', f'"ProductName", "{nombre}"')
    reemplazar(rc, '"FileDescription", "RustDesk Remote Desktop"',
               f'"FileDescription", "{c["descripcion"]}"')
    reemplazar(rc, '"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{nombre}.exe"')

    # Logo e íconos
    ico = (AQUI / "marca/icono.ico").read_bytes()
    for f in ("res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
        (r / f).write_bytes(ico)
    with Image.open(AQUI / "marca/icono.png") as icono:
        for f, lado in (("res/icon.png", 1024), ("res/32x32.png", 32), ("res/64x64.png", 64),
                        ("res/128x128.png", 128), ("res/128x128@2x.png", 256),
                        ("flutter/assets/icon.png", 256)):
            icono.resize((lado, lado), Image.LANCZOS).save(r / f)
    (r / "flutter/assets/logo.png").write_bytes((AQUI / "marca/logo.png").read_bytes())

    # Tarjeta de contacto en la pantalla principal
    t = (AQUI / "contacto.dart").read_text(encoding="utf-8")
    for clave, valor in (("CODIGO", a.codigo), ("WHATSAPP_VISIBLE", c["whatsapp_visible"]),
                         ("WHATSAPP_ENLACE", c["whatsapp_enlace"]), ("WEB_VISIBLE", c["web_visible"]),
                         ("WEB_ENLACE", c["web_enlace"]), ("HORARIO", c["horario"])):
        t = t.replace(f"@@{clave}@@", dart(valor))
    (r / "flutter/lib/desktop/widgets/nelcom_contact.dart").write_text(t, encoding="utf-8")
    casa = r / "flutter/lib/desktop/pages/desktop_home_page.dart"
    reemplazar(casa, "import '../widgets/button.dart';\n",
               "import '../widgets/button.dart';\nimport '../widgets/nelcom_contact.dart';\n")
    reemplazar(casa, "      if (!isOutgoingOnly) buildPasswordBoard(context),\n",
               "      if (!isOutgoingOnly) buildPasswordBoard(context),\n"
               "      const NelcomContactCard(),\n")

    # Con la tarjeta el panel es más alto: que se desplace en vez de cortarse
    reemplazar(casa, """                SingleChildScrollView(
                  controller: _leftPaneScrollController,
                  child: Column(
                    key: _childKey,
                    children: children,
                  ),
                ),
                Expanded(child: Container())
""", """                Expanded(
                  child: SingleChildScrollView(
                    controller: _leftPaneScrollController,
                    child: Column(
                      key: _childKey,
                      children: children,
                    ),
                  ),
                ),
""")

    # Enlace al código fuente en "Acerca de" (lo pide la licencia AGPL)
    ajustes = r / "flutter/lib/desktop/pages/desktop_setting_page.dart"
    reemplazar(ajustes, "import 'package:flutter_hbb/desktop/pages/desktop_tab_page.dart';\n",
               "import 'package:flutter_hbb/desktop/pages/desktop_tab_page.dart';\n"
               "import 'package:flutter_hbb/desktop/widgets/nelcom_contact.dart';\n")
    ancla = """              Container(
                decoration: const BoxDecoration(color: Color(0xFF2c8cff)),
"""
    reemplazar(ajustes, ancla, """              InkWell(
                  onTap: () {
                    launchUrlString(kNelcomSourceUrl);
                  },
                  child: const Text(
                    'Versión modificada por Nelcom: código fuente (AGPL-3.0)',
                    style: linkStyle,
                  ).marginSymmetric(vertical: 4.0)),
""" + ancla)
    print(f"Marca {nombre} aplicada.")


if __name__ == "__main__":
    main()
