# Skill : routeur IA — jev_route

## Objectif

Choisir automatiquement le bon profil de l'agent Hermes (`coding-agent`, `free-agent` ou `fast-agent`) pour une demande utilisateur, avec un profil de secours si le routage est incertain ou en erreur.

C'est le composant qui décide, avant toute réponse, quel "cerveau" de l'agent doit traiter la demande. Cela évite d'envoyer une question simple à un modèle lourd et coûteux, et de confier du code à un profil généraliste.

## Entrées

- La demande de l'utilisateur (texte libre)
- Une clé API OpenRouter (fichier `.env` ou variable d'environnement `OPENROUTER_API_KEY`)
- Optionnellement un chemin de fichier `.env` personnalisé via `HERMES_ENV`

## Fonctionnement

1. **Chargement de la config** — lit le fichier `.env` (clé API, paramètres) sans rien afficher à l'écran.
2. **Interrogation du modèle de routage** — envoie la demande à un petit modèle spécialisé (`jev-1.13`) qui répond avec un profil choisi parmi les trois autorisés.
3. **Validation stricte** — vérifie que le profil retourné fait bien partie des trois autorisés. Sinon, fallback sur `free-agent`.
4. **Vérification de la confiance** — si le modèle répond avec une confiance inférieure à 0,6, le routage n'est pas considéré comme fiable et on tombe sur `free-agent`.
5. **Gestion d'erreur** — si le modèle est joignable (réseau, clé invalide, timeout), le message d'erreur s'affiche et `free-agent` est utilisé comme secours.
6. **Sortie** — affiche le profil choisi et son niveau de confiance, puis quitte avec code 0 (routage effectué) ou 1 (erreur fatale : pas de clé API, pas d'argument).

## Profils disponibles

| Profil | Quand l'utiliser |
|--------|------------------|
| `coding-agent` | Tâches de code : écrire des scripts, déboguer, refactoriser, Docker, git, APIs, automatisation |
| `free-agent` | Tâches générales : analyse, écriture, recherche, planification, questions, création |
| `fast-agent` | Réponses rapides : oui/non, simple recherche, une-ligne, délégation à un sous-agent |

## Exemple d'utilisation

```bash
python3 jev_route.py "écris un script bash qui sauvegarde mes logs"
# → coding-agent (confiance: 0.87)

python3 jev_route.py "quelle est la capitale de la France ?"
# → free-agent (confiance: 0.92)

python3 jev_route.py "ok"
# → fast-agent (confiance: 0.78)
```

## Tests

10 tests unitaires dans `tests/test_jev_route.py`, sans réseau ni clé API :
- validation du profil retourné
- fallback sur profil inconnu
- fallback sur confiance trop faible
- fallback sur erreur d'API
- chargement du fichier `.env`
- absence de clé API → code de sortie 1

Les appels externes (réseau, API) sont simulés : les tests prouvent que la logique de routage est correcte, pas qu'un appel API réel aboutit.

## Limites

- Dépend d'une clé API OpenRouter valide : sans elle, le script s'arrête (code 1).
- Le modèle de routage peut se tromper : le fallback sur `free-agent` est une sécurité, pas une garantie.
- Les tests ne font pas d'appel réseau réel : ils vérifient la logique, pas la connexion à l'API.
- Ce script est un extrait public. La configuration réelle (clé API, fichier `.env` utilisé en production) n'est pas publiée.

## Fichiers liés

- `scripts/jev_route.py` — implémentation complète (114 lignes)
- `tests/test_jev_route.py` — 10 tests unitaires
- `docs/technical.md` — documentation technique globale du projet