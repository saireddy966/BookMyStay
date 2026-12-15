from django.core.mail.backends.filebased import EmailBackend


class DevelopmentEmailBackend(EmailBackend):
    """Save readable development messages with reset URLs on a single line."""

    def write_message(self, message):
        text = f"To: {', '.join(message.to)}\nSubject: {message.subject}\n\n{message.body}\n"
        self.stream.write(text.encode('utf-8'))
