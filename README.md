# FlowTask — Application de productivité personnelle

> Application web full stack permettant de gérer ses tâches, planifier ses journées, suivre ses habitudes et s'organiser au quotidien.

---

## Objectifs du projet

FlowTask a été conçu pour répondre à un besoin concret : **aider les gens à mieux s'organiser et à mener à bien leurs tâches quotidiennes**. L'application offre un espace personnel complet où chaque utilisateur peut :

- Gérer ses tâches avec priorités et dates d'échéance
- Planifier ses journées heure par heure
- Suivre et ancrer de bonnes habitudes quotidiennes
- Visualiser sa progression sur un tableau de bord clair

---

## Stack technique

| Côté | Technologie | Rôle |
|------|-------------|------|
| **Backend** | Django 6 + Django REST Framework | API REST, logique métier, base de données |
| **Auth** | djangorestframework-simplejwt | Authentification par tokens JWT |
| **CORS** | django-cors-headers | Communication frontend ↔ backend |
| **Base de données** | SQLite | Stockage des données (dev) |
| **Frontend** | React 18 + Vite | Interface utilisateur dynamique |
| **Routing** | React Router DOM | Navigation entre les pages |
| **HTTP** | Axios | Appels à l'API avec intercepteurs JWT |
| **Notifications** | React Toastify | Confirmations et messages d'erreur |
| **Style** | CSS custom (variables, grid, flexbox) | Design responsive sans framework |

---

## Architecture du projet

```
projetDjango/
│
├── todoproject/                    # Projet Django
│   ├── manage.py
│   ├── db.sqlite3                  # Base de données
│   │
│   ├── todoproject/                # Configuration Django
│   │   ├── settings.py             # Paramètres (JWT, CORS, apps)
│   │   ├── urls.py                 # Routage principal → /api/
│   │   └── wsgi.py
│   │
│   └── tasks/                      # Application principale
│       ├── models.py               # Modèles : Category, Task, Habit, HabitLog
│       ├── serializers.py          # Sérialisation DRF + JWT personnalisé
│       ├── views.py                # Vues API (fonctions décorées)
│       ├── urls.py                 # Routes API complètes
│       ├── admin.py                # Interface d'administration
│       └── migrations/
│
├── frontend/                       # Application React
│   ├── index.html
│   ├── vite.config.js
│   │
│   └── src/
│       ├── main.jsx                # Point d'entrée React
│       ├── App.jsx                 # Routeur principal + AuthProvider
│       ├── index.css               # Design system (variables, composants)
│       ├── landing.css             # Styles de la page d'accueil
│       │
│       ├── api/                    # Couche d'accès à l'API
│       │   ├── axios.js            # Instance Axios + intercepteurs JWT
│       │   ├── auth.js             # register, login, me, updateMe, changePassword
│       │   ├── tasks.js            # CRUD tâches + toggle + stats
│       │   ├── categories.js       # CRUD catégories
│       │   └── habits.js           # CRUD habitudes + toggle quotidien
│       │
│       ├── context/
│       │   └── AuthContext.jsx     # État d'authentification global (login/logout)
│       │
│       ├── components/
│       │   ├── Layout.jsx          # Sidebar + menu hamburger mobile
│       │   ├── PrivateRoute.jsx    # Protection des routes (PrivateRoute / PublicRoute)
│       │   └── Spinner.jsx         # Indicateur de chargement
│       │
│       └── pages/
│           ├── LandingPage.jsx     # Page d'accueil publique (hero, features, CTA)
│           ├── LoginPage.jsx       # Connexion
│           ├── RegisterPage.jsx    # Inscription
│           ├── DashboardPage.jsx   # Tableau de bord (stats, tâches du jour, habitudes)
│           ├── TasksPage.jsx       # Liste des tâches (filtres, recherche, actions)
│           ├── TaskFormPage.jsx    # Créer / modifier une tâche
│           ├── PlannerPage.jsx     # Planificateur journalier
│           ├── HabitsPage.jsx      # Suivi des habitudes
│           ├── CategoriesPage.jsx  # Gestion des catégories
│           └── ProfilePage.jsx     # Profil utilisateur + changement de mot de passe
│
└── venv/                           # Environnement virtuel Python
```

---

## Modèle de données

```
User (Django built-in)
 ├── Category    (name, color, user)
 ├── Task        (title, description, priority, status, due_date, category, user)
 ├── Habit       (name, icon, user)
 └── HabitLog    (habit, date)   ← un enregistrement par jour coché
```

### Champs notables

**Task**
- `priority` : `low` | `medium` | `high`
- `status`   : `todo` | `in_progress` | `done`
- `due_date` : date optionnelle d'échéance

**HabitLog**
- Contrainte `unique_together(habit, date)` — une seule entrée par habitude par jour

---

## API REST

Toutes les routes sont préfixées par `/api/`.

### Authentification
| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/auth/register/` | Créer un compte |
| POST | `/auth/token/` | Se connecter (retourne access + refresh) |
| POST | `/auth/token/refresh/` | Renouveler le token d'accès |
| GET / PUT | `/auth/me/` | Lire / modifier le profil |
| POST | `/auth/change-password/` | Changer le mot de passe |

### Tâches
| Méthode | Route | Description |
|---------|-------|-------------|
| GET / POST | `/tasks/` | Lister (avec filtres) / créer |
| GET / PUT / DELETE | `/tasks/<id>/` | Détail / modifier / supprimer |
| PATCH | `/tasks/<id>/toggle/` | Basculer `todo` ↔ `done` |

Paramètres de filtre : `?status=`, `?priority=`, `?category=`, `?date=`, `?search=`, `?overdue=true`

### Catégories
| Méthode | Route | Description |
|---------|-------|-------------|
| GET / POST | `/categories/` | Lister / créer |
| PUT / DELETE | `/categories/<id>/` | Modifier / supprimer |

### Habitudes
| Méthode | Route | Description |
|---------|-------|-------------|
| GET / POST | `/habits/` | Lister / créer |
| DELETE | `/habits/<id>/` | Supprimer |
| POST | `/habits/<id>/toggle/` | Cocher / décocher pour aujourd'hui |

### Statistiques
| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/stats/` | Compteurs pour le tableau de bord |

---

## Pages de l'application

| Route | Page | Accès |
|-------|------|-------|
| `/` | Landing page (hero animé, fonctionnalités, CTA) | Public |
| `/login` | Connexion | Public |
| `/register` | Inscription | Public |
| `/dashboard` | Tableau de bord | Privé |
| `/tasks` | Liste des tâches avec filtres | Privé |
| `/tasks/new` | Créer une tâche | Privé |
| `/tasks/:id/edit` | Modifier une tâche | Privé |
| `/planner` | Planificateur journalier | Privé |
| `/habits` | Suivi des habitudes | Privé |
| `/categories` | Gestion des catégories | Privé |
| `/profile` | Profil et sécurité | Privé |

---

## Lancer le projet en développement

### Prérequis
- Python 3.12+
- Node.js 20+

### Backend Django

```bash
# Depuis la racine du projet
cd todoproject
python manage.py runserver
# → http://localhost:8000
```

### Frontend React

```bash
cd frontend
npm install       # première fois uniquement
npm run dev
# → http://localhost:5173
```

> Le backend Django doit être lancé en même temps que le frontend.

---

## Fonctionnalités réalisées

- [x] Inscription et connexion sécurisées (JWT)
- [x] Espace personnel isolé par utilisateur
- [x] CRUD complet des tâches (priorité, statut, échéance, catégorie)
- [x] Filtres et recherche sur les tâches
- [x] Basculement rapide de statut (todo ↔ done)
- [x] Gestion des catégories avec couleurs personnalisées
- [x] Planificateur journalier (navigation par date, groupement par priorité)
- [x] Suivi des habitudes quotidiennes avec icônes
- [x] Tableau de bord avec statistiques et barres de progression
- [x] Page de profil (modifier ses informations, changer de mot de passe)
- [x] Landing page publique moderne et animée
- [x] Interface responsive (desktop, tablette, mobile)
- [x] Notifications toast (succès, erreurs)
- [x] Indicateur de chargement

## Améliorations possibles

- [ ] Vue semaine / mois dans le planificateur
- [ ] Page de statistiques avancées (courbes, tendances)
- [ ] Mode sombre
- [ ] Notifications par email pour les échéances
- [ ] Déploiement (PostgreSQL + Railway/Render + Vercel)

---

## Auteur

Projet développé dans le cadre d'un apprentissage full stack Django + React.
