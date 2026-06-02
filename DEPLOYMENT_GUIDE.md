# Guide de Déploiement Simplifié (CotizPro)

Ce guide t'explique comment déployer l'application sur un serveur VPS (ex: Ubuntu, Debian) en quelques étapes très simples. Grâce à l'architecture "boîte noire" via Docker, la procédure est grandement facilitée.

## 1. Prérequis sur le serveur (VPS)

Connecte-toi à ton VPS via SSH :
```bash
ssh root@IP_DE_TON_SERVEUR
```

### Installer Docker et Git
Assure-toi que Docker, Docker Compose et Git sont installés. Sur Ubuntu :
```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer Docker et Git
sudo apt install -y docker.io docker-compose git

# Activer Docker au démarrage
sudo systemctl enable --now docker
```

## 2. Récupérer le code

Clone ton dépôt Git sur le serveur :
```bash
# Remplace le lien par celui de ton dépôt GitHub/GitLab
git clone https://github.com/pathEnable/cotiz.git cotizpro
cd cotizpro
```

*(Si ton dépôt est privé, il faudra générer une clé SSH sur le serveur ou utiliser un Personal Access Token).*

## 3. Lancer l'application

Le projet contient un script `deploy.sh` qui s'occupe de tout (télécharger le code, construire les images Docker, lancer l'application et appliquer la base de données).

```bash
# Rendre le script exécutable
chmod +x deploy.sh

# Lancer le déploiement
./deploy.sh
```

## 4. Accéder à l'application

C'est tout ! 🎉
L'application est maintenant accessible directement via l'adresse IP de ton serveur dans ton navigateur :
👉 `http://IP_DE_TON_SERVEUR/`

Nginx redirigera automatiquement :
- `http://IP_DE_TON_SERVEUR/` -> vers l'interface graphique (Frontend).
- `http://IP_DE_TON_SERVEUR/api/` -> vers le moteur de l'application (Backend).
- `http://IP_DE_TON_SERVEUR/docs` -> vers la documentation technique (Swagger).

## Mises à jour futures

Pour mettre à jour l'application après avoir poussé de nouvelles modifications sur Git, il suffit de se connecter au serveur, d'aller dans le dossier, et de relancer le script :
```bash
cd cotizpro
./deploy.sh
```
