# Système Bancaire Simulatoire - Backend Django REST Framework

Application backend pour un système bancaire simulatoire avec authentification JWT et gestion des rôles (Admin, Banquier, Client).

## Installation

1. Créer un environnement virtuel :
```bash
python -m venv env
```

2. Activer l'environnement virtuel :
```bash
# Windows
env\Scripts\activate

# Linux/Mac
source env/bin/activate
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

4. Appliquer les migrations :
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Créer un superutilisateur :
```bash
python manage.py createsuperuser
```

6. Lancer le serveur :
```bash
python manage.py runserver
```

## Structure de l'API

### Authentification

- `POST /api/auth/register/` - Inscription
- `POST /api/auth/login/` - Connexion (retourne access et refresh tokens)
- `POST /api/auth/logout/` - Déconnexion
- `POST /api/auth/refresh/` - Rafraîchir le token
- `POST /api/auth/change-password/` - Changer le mot de passe

### Utilisateurs

- `GET /api/users/` - Liste des utilisateurs (Admin uniquement)
- `POST /api/users/` - Créer un utilisateur (Admin uniquement)
- `GET /api/users/{id}/` - Détails d'un utilisateur
- `PUT /api/users/{id}/` - Modifier un utilisateur (Admin uniquement)
- `DELETE /api/users/{id}/` - Supprimer un utilisateur (Admin uniquement)
- `GET /api/users/profile/` - Profil de l'utilisateur connecté
- `PUT /api/users/profile/` - Modifier son profil

### Comptes Bancaires

- `GET /api/comptes/` - Liste des comptes (Admin/Banquier: tous, Client: les siens)
- `POST /api/comptes/` - Créer un compte (Admin uniquement)
- `GET /api/comptes/{id}/` - Détails d'un compte
- `PUT /api/comptes/{id}/` - Modifier un compte (Admin uniquement)
- `DELETE /api/comptes/{id}/` - Supprimer un compte (Admin uniquement)

### Cartes Bancaires

- `GET /api/cartes/` - Liste des cartes (avec masquage pour clients)
- `POST /api/cartes/` - Créer une carte (Admin/Banquier)
- `GET /api/cartes/{id}/` - Détails d'une carte
- `PUT /api/cartes/{id}/` - Modifier une carte (Admin/Banquier)
- `POST /api/cartes/{id}/bloquer/` - Bloquer une carte (Admin/Banquier)
- `POST /api/cartes/{id}/debloquer/` - Débloquer une carte (Admin/Banquier)

### Transactions

- `GET /api/transactions/` - Liste des transactions (avec filtres)
- `POST /api/transactions/` - Créer une transaction
- `GET /api/transactions/{id}/` - Détails d'une transaction
- `PUT /api/transactions/{id}/` - Modifier une transaction (Admin/Banquier)
- `DELETE /api/transactions/{id}/` - Supprimer une transaction (Admin uniquement)
- `GET /api/transactions/mes_transactions/` - Mes transactions (Client uniquement)
- `GET /api/transactions/export_csv/` - Exporter en CSV (limite selon rôle)
- `POST /api/transactions/{id}/approuver/` - Approuver une transaction (Admin/Banquier)
- `POST /api/transactions/{id}/rejeter/` - Rejeter une transaction (Admin/Banquier)

### Notifications Fraude

- `GET /api/notifications/` - Liste des notifications (Client: les siennes)
- `GET /api/notifications/{id}/` - Détails d'une notification
- `POST /api/notifications/{id}/marquer_lu/` - Marquer comme lue
- `POST /api/notifications/{id}/archiver/` - Archiver une notification

### Décisions

- `GET /api/decisions/` - Liste des décisions (Admin/Banquier)
- `POST /api/decisions/` - Créer une décision (Admin/Banquier)
- `GET /api/decisions/{id}/` - Détails d'une décision

### Dashboard

- `GET /api/dashboard/stats/` - Statistiques selon le rôle

## Permissions par Rôle

### Client
- Consulter uniquement son propre compte et solde
- Voir ses cartes bancaires (numéros masqués)
- Consulter historique de ses transactions uniquement
- Filtrer ses transactions (date, montant, pays)
- Modifier son profil personnel
- Changer son mot de passe
- Voir ses notifications de fraude
- Marquer notifications comme lues/archivées
- Exporter ses transactions en CSV

### Banquier
- Consulter toutes les transactions en temps réel
- Filtrer et rechercher transactions (critères multiples)
- Approuver/Rejeter transactions flaggées
- Bloquer/Débloquer cartes bancaires
- Ajouter notes et commentaires sur transactions
- Consulter historique des décisions
- Exporter transactions (max 1000 lignes)
- Accéder aux dashboards analytiques
- **RESTRICTION** : Pas de création/modification d'utilisateurs

### Admin
- Tous les droits (CRUD complet)
- Créer/Modifier/Supprimer utilisateurs
- Créer/Modifier comptes bancaires
- Créer/Modifier cartes bancaires
- Gérer tous les paramètres système

## Utilisation de l'API

### Exemple d'inscription

```bash
POST /api/auth/register/
{
    "username": "client1",
    "email": "client1@example.com",
    "password": "password123",
    "password_confirm": "password123",
    "user_type": "client",
    "first_name": "John",
    "last_name": "Doe"
}
```

### Exemple de connexion

```bash
POST /api/auth/login/
{
    "username": "client1",
    "password": "password123"
}
```

Réponse :
```json
{
    "refresh": "...",
    "access": "...",
    "user": {...}
}
```

### Utiliser le token

Ajouter dans les headers :
```
Authorization: Bearer <access_token>
```

## Filtres disponibles

### Transactions
- `?statut=en_attente` - Filtrer par statut
- `?pays=France` - Filtrer par pays
- `?flag_fraude=true` - Filtrer les transactions suspectes
- `?compte_source=<id>` - Filtrer par compte source
- `?ordering=-date_transaction` - Trier par date (décroissant)

### Cartes
- `?statut=active` - Filtrer par statut
- `?compte=<id>` - Filtrer par compte

### Notifications
- `?type_alerte=transaction_suspecte` - Filtrer par type
- `?lu=false` - Filtrer les non lues
- `?archivee=false` - Filtrer les non archivées

## Notes

- Les numéros de cartes sont automatiquement masqués pour les clients
- Les IBAN sont générés automatiquement lors de la création d'un compte
- Les numéros de cartes sont générés automatiquement
- Le système utilise JWT pour l'authentification avec refresh tokens
- CORS est configuré pour NextJS (localhost:3000)
