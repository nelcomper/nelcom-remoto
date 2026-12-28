import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

const kNelcomSourceUrl = @@CODIGO@@;
const _whatsappText = @@WHATSAPP_VISIBLE@@;
const _whatsappUrl = @@WHATSAPP_ENLACE@@;
const _webText = @@WEB_VISIBLE@@;
const _webUrl = @@WEB_ENLACE@@;
const _hours = <String>@@HORARIO@@;

/// Tarjeta con los datos de contacto que se muestra en la pantalla principal.
class NelcomContactCard extends StatelessWidget {
  const NelcomContactCard({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final color = Theme.of(context).textTheme.titleLarge?.color;
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        border: Border.all(color: const Color(0xFF1C7CC4)),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('¿Necesitas ayuda?',
              style: TextStyle(
                  fontSize: 13, fontWeight: FontWeight.w600, color: color)),
          const SizedBox(height: 6),
          _link(Icons.chat_outlined, 'WhatsApp $_whatsappText', _whatsappUrl,
              const Color(0xFF128C4A)),
          _link(Icons.language, _webText, _webUrl, const Color(0xFF1C7CC4)),
          const SizedBox(height: 4),
          for (final line in _hours)
            Padding(
              padding: const EdgeInsets.only(top: 2),
              child: Text(line,
                  style:
                      TextStyle(fontSize: 11, color: color?.withOpacity(0.7))),
            ),
        ],
      ),
    );
  }

  Widget _link(IconData icon, String text, String url, Color color) {
    return InkWell(
      onTap: () => launchUrl(Uri.parse(url)),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 3),
        child: Row(
          children: [
            Icon(icon, size: 15, color: color),
            const SizedBox(width: 5),
            Expanded(
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: Alignment.centerLeft,
                child: Text(text,
                    style: TextStyle(
                        fontSize: 12.5,
                        color: color,
                        fontWeight: FontWeight.w500)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
