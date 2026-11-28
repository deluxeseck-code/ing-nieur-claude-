---
name: oggang-topic-research
description: Choisit et vérifie le sujet d'une vidéo OG GANG — génère des candidats, les note, choisit un angle original, vérifie chaque fait par recherche web et produit 01_topic_research.md. Utilisé par /oggang.
---

# Recherche et choix du sujet

## Catégories prioritaires
1. Histoires incroyables · 2. Argent et économie simplifiés · 3. Psychologie et comportement · 4. Science étonnante · 5. Histoire surprenante · 6. Arnaques et manipulation · 7. Vie quotidienne expliquée · 8. Mystères et curiosités · 9. Expériences sociales · 10. Concepts difficiles simplifiés.

Alterne les catégories d'une vidéo à l'autre (voir `research/topic_backlog.md`, colonne catégorie).

## Étape 1 : candidats (3 à 5)
Pour chacun, note de 1 à 5 sur ces critères :
| Critère | Question |
|---|---|
| Curiosité | Le hook donne-t-il envie de savoir en moins de 2 s ? |
| Visuel | Le mécanisme peut-il se **dessiner** (objets, flux, avant/après) ? |
| Valeur | Le spectateur apprend-il quelque chose de vrai et d'utile ? |
| Mécanisme | Y a-t-il un « comment ça marche » surprenant ? |
| Progression | Peut-on raconter en étapes avec un retournement ? |
| Casting | Oggy et les Cafards peuvent-ils **jouer** les rôles (naïf, rusé, glouton, lucide) ? |
| Rétention | Y a-t-il une raison de rester jusqu'à la fin (révélation tardive) ? |
| Commentaires | Le sujet suscite-t-il naturellement des réactions (vécu, débat, « moi aussi ») ? |
| Fraîcheur | L'angle évite-t-il le déjà-vu ? |
| Vérifiabilité | Les faits clés sont-ils confirmables par 2 sources fiables ? |

Score minimal pour être retenu : **36/50** et **Vérifiabilité ≥ 4**.

## Étape 2 : angle
Formule : *« La plupart des gens savent X. Ce qu'ils ignorent, c'est Y. »* L'angle doit tenir en une phrase et porter un **mécanisme**, pas une simple anecdote.

## Étape 3 : tendances (facultatif)
Pour affirmer qu'un sujet est **actuel**, fais une WebSearch datée (« … 2026 ») et cite-la. Sinon, écris : « sujet intemporel, pas de recherche de tendance ».

## Étape 4 : vérification des faits
- Chaque fait, date, chiffre ou nom utilisé dans le script doit apparaître dans la table :
  `| Fait | Formulation exacte prévue | Sources (URL) | Statut |`, avec un statut parmi **Confirmé** (2 sources concordantes ou une source de référence), **Incertain** (sources divergentes, à formuler prudemment ou retirer), **Écarté**.
- Note les **divergences** entre sources (ex. « 45 jours » contre « 90 jours »).
- Les calculs (pourcentages, croissances) sont **refaits et montrés** dans le document.
- La lecture directe de pages peut être bloquée : utilise `WebSearch` (mode `standard`, puis `extended` si c'est maigre). Ne cite que ce que les résultats disent réellement.
- Distingue **partie réelle** et **mise en scène fictive** (les personnages).

## Livrable : `01_topic_research.md`
1. Candidats et notes (tableau)
2. Sujet retenu, catégorie, angle, pourquoi maintenant ou pourquoi intemporel
3. Résumé du mécanisme en 5 lignes, compréhensible par un enfant de 12 ans
4. Table des faits (statuts, sources)
5. Calculs
6. Risques : sensibilité, simplifications assumées, ce qu'il ne faut **pas** dire
7. Sources (liste des URL)
