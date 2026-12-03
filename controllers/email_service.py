import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

from flask import current_app


def enviar_correo_html(destinatario, asunto, contenido_html, contenido_texto):
    config = current_app.config
    servidor = config.get('MAIL_SERVER')
    puerto = config.get('MAIL_PORT', 587)
    usuario = config.get('MAIL_USERNAME')
    clave = config.get('MAIL_PASSWORD')
    remitente = config.get('MAIL_DEFAULT_SENDER') or usuario
    nombre_remitente = config.get('MAIL_SENDER_NAME', 'Escuela Enrique Pinto Fernández')

    if not all((servidor, puerto, usuario, clave, remitente, destinatario)):
        current_app.logger.error('Falta configurar una o más variables SMTP para enviar correo.')
        return False

    mensaje = EmailMessage()
    mensaje['Subject'] = asunto
    mensaje['From'] = formataddr((nombre_remitente, remitente))
    mensaje['To'] = destinatario
    mensaje.set_content(contenido_texto, subtype='plain', charset='utf-8')
    mensaje.add_alternative(contenido_html, subtype='html', charset='utf-8')

    try:
        contexto = ssl.create_default_context()
        if config.get('MAIL_USE_SSL'):
            with smtplib.SMTP_SSL(servidor, puerto, context=contexto, timeout=25) as smtp:
                smtp.login(usuario, clave)
                smtp.send_message(mensaje)
        else:
            with smtplib.SMTP(servidor, puerto, timeout=25) as smtp:
                smtp.ehlo()
                if config.get('MAIL_USE_TLS', True):
                    smtp.starttls(context=contexto)
                    smtp.ehlo()
                smtp.login(usuario, clave)
                smtp.send_message(mensaje)
        return True
    except Exception:
        current_app.logger.exception('No se pudo enviar el correo mediante SMTP.')
        return False
