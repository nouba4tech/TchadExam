# Langues de la plateforme

L'interface est disponible en français, en anglais et en arabe littéraire (arabe standard moderne). Le français est la langue de référence. Le sélecteur de langue se trouve dans la barre de navigation ; le choix est conservé dans un cookie et s'applique également aux formulaires et à l'administration Django.

Les traductions de l'interface sont dans `locale/en/LC_MESSAGES/django.po` et `locale/ar/LC_MESSAGES/django.po`. Le catalogue français utilise les textes source. Après une modification de traduction, compile les catalogues avec :

```powershell
pip install -r requirements\dev.txt
python scripts\compile_translations.py
```

Les fichiers `.mo` compilés sont nécessaires à l'exécution et doivent être conservés avec les `.po`. Les développeurs peuvent aussi utiliser `django-admin compilemessages` s'ils ont installé GNU gettext.

Les niveaux et matières de référence ont un libellé français, anglais et arabe. Quand tu crées un nouveau niveau ou une nouvelle matière dans l'administration, renseigne également ses champs de traduction. Les titres, descriptions et contenus de cours/examens saisis par l'équipe éditoriale restent dans la langue dans laquelle ils ont été saisis, sauf si leurs variantes traduites sont renseignées. Les ressources documentaires permettent de saisir une description distincte en anglais et en arabe.

En arabe, la page utilise l'attribut HTML RTL (`dir="rtl"`) et une mise en page adaptée à l'écriture de droite à gauche.
