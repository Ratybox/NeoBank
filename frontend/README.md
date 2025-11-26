# BankApp Frontend

Interface frontend moderne pour le système bancaire, construite avec Next.js 16, TypeScript, Tailwind CSS et inspirée du design de Wise.

## Installation

1. Installer les dépendances :
```bash
npm install
```

2. Créer un fichier `.env.local` :
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

3. Lancer le serveur de développement :
```bash
npm run dev
```

L'application sera accessible sur [http://localhost:3000](http://localhost:3000)

## Structure du projet

```
frontend/
├── app/                    # Pages Next.js App Router
│   ├── (dashboard)/       # Pages protégées avec layout
│   │   ├── dashboard/     # Tableau de bord
│   │   ├── comptes/       # Gestion des comptes
│   │   ├── cartes/        # Gestion des cartes
│   │   ├── transactions/  # Historique des transactions
│   │   ├── notifications/ # Notifications (clients)
│   │   └── decisions/     # Décisions (banquiers)
│   ├── login/             # Page de connexion
│   ├── register/          # Page d'inscription
│   └── layout.tsx         # Layout principal
├── components/            # Composants React
│   ├── ui/                # Composants UI réutilisables
│   ├── Sidebar.tsx        # Barre latérale
│   └── Header.tsx         # En-tête
├── lib/                   # Utilitaires et API
│   ├── api.ts             # Client API Axios
│   └── utils.ts           # Fonctions utilitaires
└── store/                 # Store Zustand
    ├── authStore.ts       # État d'authentification
    └── uiStore.ts         # État UI (sidebar, etc.)
```

## Fonctionnalités

### Authentification
- Inscription utilisateur
- Connexion avec JWT
- Gestion automatique du refresh token
- Déconnexion

### Tableau de bord
- Vue différente selon le rôle (Client, Banquier, Admin)
- Statistiques en temps réel
- Cartes de résumé (KPIs)

### Gestion des comptes
- Liste des comptes bancaires
- Affichage du solde
- Copie de l'IBAN
- Création de comptes (Admin uniquement)

### Gestion des cartes
- Liste des cartes avec numéros masqués
- Affichage des limites
- Blocage/Déblocage (Banquier/Admin)
- Création de cartes (Banquier/Admin)

### Transactions
- Historique des transactions
- Filtres avancés (statut, pays)
- Approuver/Rejeter (Banquier/Admin)
- Export CSV
- Vue personnalisée pour les clients

### Notifications
- Liste des notifications de fraude
- Marquer comme lue
- Archiver
- Badges de notification non lues

### Décisions (Banquier/Admin)
- Historique des décisions
- Notes et commentaires
- Création de nouvelles décisions

## Design

Le design est inspiré de Wise avec :
- Palette de couleurs moderne (bleu #00B9FF)
- Interface épurée et professionnelle
- Animations fluides avec Framer Motion
- Responsive design
- Sidebar rétractable

## Technologies utilisées

- **Next.js 16** - Framework React
- **TypeScript** - Typage statique
- **Tailwind CSS** - Styling
- **Zustand** - Gestion d'état
- **Axios** - Client HTTP
- **React Hook Form** - Gestion de formulaires
- **Framer Motion** - Animations
- **Lucide React** - Icônes

## Permissions par rôle

### Client
- Accès à ses propres comptes et transactions
- Voir ses cartes (numéros masqués)
- Gérer ses notifications
- Modifier son profil

### Banquier
- Accès à toutes les transactions
- Approuver/Rejeter transactions
- Bloquer/Débloquer cartes
- Créer des décisions
- Export CSV (max 1000 lignes)

### Admin
- Accès complet (CRUD sur tout)
- Gestion des utilisateurs
- Gestion des comptes et cartes
- Toutes les fonctionnalités

## Développement

### Ajouter une nouvelle page

1. Créer le fichier dans `app/(dashboard)/nouvelle-page/page.tsx`
2. Ajouter l'item dans `components/Sidebar.tsx` si nécessaire
3. Créer les appels API dans `lib/api.ts` si nécessaire

### Ajouter un nouveau composant UI

1. Créer le fichier dans `components/ui/`
2. Utiliser les utilitaires de `lib/utils.ts` (cn, etc.)
3. Suivre le style existant

## Notes

- L'API backend doit être démarrée sur `http://localhost:8000`
- Les tokens JWT sont stockés dans `localStorage`
- Le refresh token est géré automatiquement
- La sidebar s'adapte automatiquement sur mobile