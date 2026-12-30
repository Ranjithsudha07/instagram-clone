from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from accounts.models import UserProfile
class Command(BaseCommand):
    help = "Create a local demo user; set its password interactively or with --password."
    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo_user")
        parser.add_argument("--email", default="demo@example.com")
        parser.add_argument("--password")
    def handle(self, *args, **options):
        username = options["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise CommandError(f"User '{username}' already exists; no data was changed.")
        password = options["password"]
        if not password:
            password = self._read_password()
        if not password or len(password) < 8:
            raise CommandError("Provide a password of at least 8 characters.")
        user = User.objects.create_user(username=username, email=options["email"], password=password)
        UserProfile.objects.get_or_create(user=user)
        self.stdout.write(self.style.SUCCESS(f"Created demo user '{user.username}'."))
    def _read_password(self):
        from getpass import getpass
        first = getpass("Demo password: ")
        second = getpass("Confirm demo password: ")
        if first != second:
            raise CommandError("Passwords do not match.")
        return first
