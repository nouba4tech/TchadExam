"""Prépare la production à chaque déploiement, sans action manuelle.

Variables d'environnement (toutes facultatives) :

- ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD : crée le compte administrateur
  s'il n'existe pas (le mot de passe n'est jamais modifié ensuite).
- MOBILE_MONEY_ACCOUNTS : numéros qui reçoivent les paiements des corrigés,
  séparés par « ; », chacun au format « Opérateur|Numéro|Nom du titulaire|Instructions ».
  Exemple : « Airtel Money|66000000|Jean Dupont|*211# puis Transfert ; Moov Money|99000000|Jean Dupont »
  Les comptes listés sont créés ou mis à jour ; ceux qui n'y figurent plus sont désactivés.
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.payments.models import MobileMoneyAccount


def parse_accounts(raw):
    accounts = []
    for order, chunk in enumerate(part for part in raw.split(";") if part.strip()):
        fields = [field.strip() for field in chunk.split("|")]
        if len(fields) < 3 or not all(fields[:3]):
            raise ValueError(f"Compte Mobile Money mal formé : « {chunk.strip()} » (attendu Opérateur|Numéro|Nom).")
        accounts.append({
            "operator": fields[0], "number": fields[1], "holder_name": fields[2],
            "instructions": fields[3] if len(fields) > 3 else "", "order": order,
        })
    return accounts


class Command(BaseCommand):
    help = "Crée l'administrateur et les comptes Mobile Money à partir des variables d'environnement."

    def handle(self, *args, **options):
        self.setup_admin()
        self.setup_mobile_money()

    def setup_admin(self):
        username = os.getenv("ADMIN_USERNAME", "").strip()
        password = os.getenv("ADMIN_PASSWORD", "")
        if not (username and password):
            self.stdout.write("Administrateur : ADMIN_USERNAME/ADMIN_PASSWORD non définis, rien à faire.")
            return
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            self.stdout.write(f"Administrateur « {username} » déjà présent.")
            return
        # L'e-mail est obligatoire : adresse de repli, à corriger ensuite dans l'admin.
        email = os.getenv("ADMIN_EMAIL", "").strip() or f"{username}@tchadexam.invalid"
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"Administrateur « {username} » créé."))

    def setup_mobile_money(self):
        raw = os.getenv("MOBILE_MONEY_ACCOUNTS", "").strip()
        if not raw:
            self.stdout.write("Mobile Money : MOBILE_MONEY_ACCOUNTS non défini, comptes gérés dans l'admin.")
            return
        try:
            accounts = parse_accounts(raw)
        except ValueError as exc:
            self.stdout.write(self.style.ERROR(str(exc)))
            return
        kept = []
        for data in accounts:
            account, _ = MobileMoneyAccount.objects.update_or_create(
                operator=data["operator"], number=data["number"],
                defaults={**data, "is_active": True},
            )
            kept.append(account.pk)
        MobileMoneyAccount.objects.exclude(pk__in=kept).update(is_active=False)
        self.stdout.write(self.style.SUCCESS(f"{len(kept)} compte(s) Mobile Money actif(s)."))
