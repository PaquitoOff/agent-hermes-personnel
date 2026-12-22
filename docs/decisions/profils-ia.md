# Pourquoi plusieurs profils IA ?

## Le contexte

L'agent ne traite pas toutes les demandes de la même manière. Une question générale ("quelle est la capitale de la France ?") ne mérite pas le même modèle qu'une demande de code ("écris un script Bash de sauvegarde").

## Les trois profils (définis dans jev_route.py)

| Profil | Usage | Pourquoi |
|--------|-------|----------|
| `free-agent` | Questions générales, conversation | Équilibré, pas spécialisé |
| `coding-agent` | Écriture, correction, analyse de code | Optimisé pour la programmation |
| `fast-agent` | Réponses courtes, décisions rapides | Latence faible, coût réduit |

## Le routage

Un petit modèle de routage (jev-1.13 via OpenRouter) analyse chaque demande et choisit le profil. Si le modèle se trompe, si sa confiance est trop faible (< 0,6) ou si l'API est injoignable, l'agent retombe sur `free-agent` (profil de secours).

## Ce que ça apporte au projet

- Coût et latence optimisés : on n'utilise pas un gros modèle pour une question simple.
- Meilleure qualité : le bon profil pour la bonne tâche.
- Fiabilité : le profil de secours évite que l'agent réponde n'importe quoi.
