# Mise en ligne et configuration de production

Le site est déployé sur Vercel ([vercel.json](../vercel.json), qui lance [scripts/vercel_build.sh](../scripts/vercel_build.sh)). Chaque déploiement installe les dépendances, applique les migrations, prépare l'administrateur et les numéros Mobile Money (`setup_production`), charge les contenus (`seed_bac_d_papers`, `import_banque_sujets`, `import_corrections`, `seed_study_resources`, `seed_formations`) puis collecte les fichiers statiques. Toutes ces commandes peuvent être relancées sans créer de doublons.

Les variables ci-dessous se règlent dans Vercel › Project › Settings › Environment Variables, puis un nouveau déploiement les applique.

## 1. Base de données (obligatoire)

Sans `DATABASE_URL`, le site utilise SQLite. Sur Vercel, ce fichier n'est pas conservé : comptes, progression et paiements sont perdus. Le journal de build affiche alors l'avertissement `core.W001`.

1. Crée une base PostgreSQL gratuite sur [Neon](https://neon.tech) (région Europe, la plus proche du Tchad).
2. Copie l'URL de connexion (`postgresql://…`) dans `DATABASE_URL`.
3. Redéploie : les migrations et les contenus sont créés automatiquement.
4. Le compte administrateur est créé au déploiement si `ADMIN_USERNAME`, `ADMIN_EMAIL` et `ADMIN_PASSWORD` sont définis (commande `setup_production`). Il n'est créé qu'une fois : change ensuite le mot de passe depuis l'admin si besoin.

## 1 bis. Corrigés payants (500 F) et Mobile Money

Les corrigés rédigés sont dans `corrections/`, qui n'est jamais committé : le dépôt est public. Ils sont publiés sous forme chiffrée dans `data/corrections.enc`, et le déploiement les déchiffre puis les importe avec la clé `CORRECTIONS_KEY`.

| Variable | Valeur |
| --- | --- |
| `CORRECTIONS_KEY` | contenu du fichier `.corrections.key` à la racine du projet (sur ton poste uniquement) |
| `MOBILE_MONEY_ACCOUNTS` | numéros qui reçoivent les 500 F, ex. `Airtel Money\|66xxxxxx\|Nom du titulaire\|*211# puis Transfert ; Moov Money\|99xxxxxx\|Nom du titulaire` |

Après avoir modifié un corrigé :

```powershell
python manage.py pack_corrections   # rechiffre data/corrections.enc
git add data/corrections.enc; git commit -m "Met à jour les corrigés"; git push
```

**Ne perds pas `.corrections.key`** : sans elle, le paquet ne peut plus être déchiffré. Garde une copie du dossier `corrections/` et de la clé hors de ton ordinateur. Sans `CORRECTIONS_KEY` (ou avec une mauvaise clé), le site se déploie quand même, mais sans corrigés.

Validation des paiements : l'élève envoie 500 F sur un des numéros, saisit la référence du SMS, puis tu valides dans l'admin (Paiements › Achats de corrigés › action « Valider »). Le corrigé est alors débloqué pour toutes les séries qui partagent le sujet.

## 2. Fichiers téléversés depuis l'admin

Les sujets, ressources et formations intégrés au dépôt (`static/`) n'en ont pas besoin. Les fichiers ajoutés plus tard dans l'admin (PDF, couvertures, photos de profil) doivent aller dans un stockage S3 compatible, sinon ils disparaissent (avertissement `core.W002`). Avec Cloudflare R2 (10 Go gratuits) :

| Variable | Valeur |
| --- | --- |
| `AWS_STORAGE_BUCKET_NAME` | nom du bucket |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | jeton d'API R2 |
| `AWS_S3_ENDPOINT_URL` | `https://<id-compte>.r2.cloudflarestorage.com` |
| `AWS_S3_CUSTOM_DOMAIN` | domaine public du bucket (ex. `fichiers.tchadexam.com`) |

## 3. Paiement CinetPay

1. Ouvre un compte marchand sur [cinetpay.com](https://cinetpay.com) et vérifie que les moyens de paiement du Tchad (Airtel Money, Moov Money) et la devise XAF sont activés pour ton compte.
2. Renseigne `CINETPAY_API_KEY`, `CINETPAY_SITE_ID` et `CINETPAY_SECRET_KEY`.
3. Crée les formules dans l'admin (Paiements › Plans) : nom, prix en XAF (multiple de 5), durée.
4. Fais un paiement test avec un petit montant.

Déroulé : l'élève connecté choisit une formule, il est envoyé sur la page CinetPay, puis CinetPay prévient le site (`/abonnements/notification/`). Le site relit toujours le statut auprès de CinetPay avant d'activer l'abonnement. Il vérifie aussi le montant et le jeton `x-token`. Un réabonnement prolonge l'abonnement en cours. Les transactions et abonnements se consultent dans l'admin.

Tant que les clés ne sont pas définies, la page des formules indique que le paiement ouvre bientôt et aucun montant n'est demandé.

### Contenus réservés aux abonnés

Rien n'est payant par défaut. Dans l'admin :

- **Sujets d'examen** : coche « corrigé réservé aux abonnés », ou sélectionne plusieurs sujets et utilise l'action « Réserver le corrigé aux abonnés ». Le sujet reste gratuit, seul le corrigé est verrouillé.
- **Ressources documentaires** : coche « réservé aux abonnés » directement dans la liste. La fiche reste visible (utile pour Google), mais l'aperçu et le téléchargement sont verrouillés.

Les visiteurs sans abonnement actif sont renvoyés vers la page des formules. Les membres de l'équipe (`is_staff`) y ont toujours accès.

> Limite : un PDF intégré au dépôt (`static/`) reste accessible à quiconque connaît son adresse exacte. Pour un contenu payant réellement protégé, téléverse le fichier dans l'admin (champ « corrigé PDF » ou « document PDF ») avec un bucket privé (`AWS_QUERYSTRING_AUTH=true`) plutôt que de l'intégrer au dépôt.

## 4. E-mails

Sans `EMAIL_HOST`, les e-mails (dont « mot de passe oublié ») sont seulement écrits dans les journaux Vercel. Pour les envoyer réellement, renseigne `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` et `DEFAULT_FROM_EMAIL` (Brevo propose 300 e-mails/jour gratuits).

## 5. Nom de domaine

1. Ajoute le domaine dans Vercel › Project › Domains et suis les instructions DNS.
2. Mets à jour `DJANGO_ALLOWED_HOSTS` (ex. `tchadexam.com,www.tchadexam.com,.vercel.app`) et `DJANGO_CSRF_TRUSTED_ORIGINS` (ex. `https://tchadexam.com,https://www.tchadexam.com`).
3. Déclare le site dans Google Search Console avec le plan du site `https://<domaine>/sitemap.xml`.

## 6. Mentions légales et suivi

- `LEGAL_PUBLISHER` : nom de l'éditeur (personne ou entreprise) affiché dans les mentions légales.
- `CONTACT_EMAIL` : adresse de contact affichée dans les pages légales.
- `SENTRY_DSN` (facultatif) : signale automatiquement les erreurs du site sur [sentry.io](https://sentry.io).

Les textes légaux sont dans `templates/core/`. Fais-les relire avant l'ouverture au public.

## 7. Banque de sujets

Les 165 PDF collectés sont copiés dans `static/papers/banque/` avec leur inventaire. Après une nouvelle collecte dans `Sujets/` :

```powershell
python manage.py import_banque_sujets --sync
```

Cette commande recopie les fichiers puis les importe. Il faut ensuite commiter `static/papers/banque/`. Les sujets marqués « non vérifié » dans l'inventaire sont importés sans être publiés : relis-les dans l'admin (Examens › Sujets d'examen) et coche « publié ».

## Vérifications

```powershell
python manage.py check --deploy --settings=config.settings.prod
pytest
```

Les SMS/WhatsApp et les tâches Celery ne tournent pas sur Vercel (pas de worker). Ils nécessiteraient un hébergement séparé avec Redis.
