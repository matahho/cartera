from django.core.management.commands.makemessages import Command as MakeMessagesCommand


class Command(MakeMessagesCommand):
    """
    Custom makemessages that disables fuzzy matching.
    """

    msgmerge_options = MakeMessagesCommand.msgmerge_options + ['--no-fuzzy-matching']
