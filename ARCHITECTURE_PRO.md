# Architecture Technique — PhotoMeta Restorer

## 1. Description
Rétro-ingénierie et restauration des métadonnées EXIF (DateTimeOriginal, localisation) à partir des dossiers et noms de clichés.

## 2. Spécifications
- **Pôle** : `06_EXTENSIONS_ET_SCRIPTS`
- **Port d'écoute** : `8093`
- **Architecture** : Serveur REST léger, interface web responsive, mode offline résilient.

## 3. Lancement Rapide
Double-cliquer sur `Lancer_Projet.bat` pour démarrer le serveur et ouvrir `http://localhost:8093`.
Pour exécuter la suite de tests unitaires, lancer `run_tests.bat`.
