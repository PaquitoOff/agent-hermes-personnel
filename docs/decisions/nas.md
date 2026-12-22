# Pourquoi un NAS ?

## Le contexte

Je voulais un agent IA qui tourne **24h/24 et 7j/7**, sans dépendre de mon PC personnel (qui s'éteint) ni d'un cloud payant (coût, vie privée).

## Pourquoi un NAS plutôt qu'un autre support ?

| Support | Pourquoi pas |
|---------|-------------|
| PC personnel | S'éteint la nuit, pas fiable 24/7 |
| Cloud public (AWS, GCP…) | Coût récurrent, données hors de mon contrôle |
| Raspberry Pi | Puissance limitée pour un agent IA + plusieurs skills |
| **NAS (OMV sur Debian)** | ✅ Toujours allumé, électricité maîtrisée, stockage local, Debian sous le capot |

## Ce que ça apporte au projet

- Apprendre à administrer une machine Linux réelle (pas une machine virtuelle d'exercice).
- Gérer les mises à jour, la sauvegarde, la surveillance d'un serveur en continu.
- Comprendre la différence entre "code qui marche sur mon PC" et "service qui tourne en production".

## Limite assumée

Le NAS est chez moi : si ma connexion ou mon électricité coupe, l'agent s'arrête. C'est un choix assumé pour un projet d'apprentissage, pas une infrastructure professionnelle.
