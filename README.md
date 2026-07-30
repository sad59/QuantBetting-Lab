# J'ai cherché un moyen de battre les paris sportifs. J'ai échoué. Et c'est la meilleure chose qui me soit arrivée.

## L'histoire, honnêtement

Je suis parti d'une conviction simple : *avec assez de données et un bon modèle, je dois pouvoir trouver un avantage.* J'avais tort — mais le chemin pour l'admettre m'a plus appris que n'importe quel succès.

Pendant plusieurs mois, j'ai testé des stratégies de paris sur **six marchés différents** : le turf français, le football, le tennis, la NBA, la MLB, et même la finance. J'ai construit des modèles XGBoost, aspiré des dizaines de milliers de matchs via des API, écrit des backtests walk-forward, croisé mes résultats avec un contradicteur.

**Le résultat tient en une phrase : je n'ai trouvé aucun avantage exploitable.**

Et pourtant, je ne considère pas ce projet comme un échec. Parce que trois fois, j'ai *cru* avoir trouvé. Trois fois, j'ai vu un chiffre mirobolant. Et trois fois, en creusant, j'ai découvert que je m'étais trompé — que ce que je prenais pour un signal n'était qu'un mirage statistique. 

Ce dépôt raconte ces trois mirages, et la méthode qui m'a empêché de perdre de l'argent réel dessus.

---

## Les trois fois où j'ai failli y croire

### 🐴 Mirage n°1 — Le turf : « Mon modèle bat le marché ! »

Mon modèle XGBoost sur le trot français affichait un résultat « honorable » : il faisait bien mieux que le hasard. J'étais fier. J'avais des dizaines de features : la forme du cheval, la « musique » de ses dernières courses, la réputation du driver, sa ferrure...

Puis j'ai fait le test qui fait mal : **retirer la cote du modèle.**

Sans la cote, mon « modèle intelligent » s'est effondré à **−26,7 %**. Pire que le hasard.

La vérité était simple et humiliante : la cote finale du PMU contenait *déjà* toute l'information que mes features tentaient de capturer. Mon modèle ne prédisait pas les courses. Il **recopiait le marché**. C'était un perroquet savant, pas un oracle.

> **La leçon** : si votre modèle de parisportif utilise la cote comme donnée d'entrée, vous ne modélisez pas le sport. Vous modélisez le marché. Et le marché, lui, a déjà raison.

### ⚽ Mirage n°2 — Le football : « +14 % sur le steam ! »

Le « steam », c'est quand la cote d'un bookmaker de référence chute brutalement — signe que de l'argent informé arrive. J'ai backtesté une stratégie : parier sur les équipes dont la cote baissait de plus de 10 %.

Résultat : **+14 % de retour, six saisons d'affilée dans le vert.** J'ai failli crier victoire.

Puis j'ai relu mon code, ligne par ligne. Et j'ai vu le piège que je m'étais tendu : mon programme **choisissait** les matchs en regardant le steam *final* (donc *après* le match), puis **pariait** à la cote d'*ouverture* — une cote haute que je n'aurais jamais pu obtenir en réalité, puisque à l'ouverture, personne ne sait encore qu'il y aura un steam.

En pariant à la seule cote réellement accessible (celle de fermeture, une fois le steam passé) : **−4 %**. Négatif. Fin de l'histoire.

> **La leçon** : un backtest qui utilise une information que vous n'avez pas *au moment de parier* n'est pas un backtest. C'est de la triche rétrospective déguisée en science.

### ⚾ Mirage n°3 — La MLB : « Le Graal à +30 % ! »

C'était le plus beau. Le « run line outsider » au baseball affichait **+30 % sur dix saisons.** Le genre de chiffre qui fait tourner la tête.

Trop beau. Alors j'ai vérifié, saison par saison. Et là : **+30 % jusqu'en 2019... puis 0 % en 2020 et 2021.** Net. Brutal.

En analysant les données, j'ai vu que l'écart entre la probabilité « promise » par la cote et la réalité passait de +19 points (sur 2010-2019) à −1 point (sur 2020-2021). Aucun bookmaker au monde n'offre 40 % de valeur gratuite pendant dix ans. C'était soit une erreur dans la source de données, soit un avantage qui a réellement existé... puis disparu. Dans les deux cas : **inexploitable aujourd'hui.**

> **La leçon** : si un avantage semble trop beau pour être vrai, c'est qu'il l'est. Toujours. Cherchez le bug avant de chercher la Ferrari.

---

## La méthode qui m'a sauvé (trois fois)

Si je n'ai pas perdu d'argent, c'est grâce à une discipline simple, que je recommande à quiconque touche à des données :

1. **Tester dans le temps, jamais dans le désordre.** Entraîner sur le passé, tester sur le futur. Pas l'inverse.
2. **Exiger la stabilité.** Un vrai avantage survit à plusieurs années, pas à un coup de chance.
3. **Retirer une donnée pour voir.** Si tout s'effondre sans elle, c'est qu'elle faisait tout le travail (souvent parce qu'elle triche).
4. **Se demander : « Aurais-je vraiment pu parier à cette cote ? »** Si la réponse est non, le résultat est fictif.
5. **Se faire contredire.** Confronter chaque résultat à quelqu'un (ou quelque chose) qui cherche activement la faille.

---

## Ce que ce projet n'est PAS

- Ce n'est **pas** un système pour gagner aux paris. Il n'y en a pas ici.
- Ce n'est **pas** une formation payante déguisée.
- Ce n'est **pas** une réussite financière.

## Ce que ce projet EST

La démonstration, code à l'appui, qu'on peut chercher honnêtement, se tromper, le reconnaître, et en tirer une méthode. 

Les marchés de paris sont efficients. C'est ce que dit la recherche académique depuis des décennies. Je l'ai redécouvert par la pratique, sur six marchés, au prix de beaucoup de lignes de code et de quelques illusions perdues.

La compétence la plus rare, dans ce domaine, ce n'est pas de trouver un avantage. C'est de **reconnaître quand il n'y en a pas** — et de ne pas se raconter d'histoires.

---

## Le code

Chaque sous-dossier contient les scripts clés d'un marché :

| Dossier | Ce qu'on y trouve |
|---------|-------------------|
| `turf/` | L'ablation qui a révélé le data leakage (avec/sans la cote) |
| `foot/` | Le backtest steam (biaisé) + sa version corrigée + le capteur temps réel |
| `tennis/` | Le value betting et son érosion dans le temps |
| `nba/` | Les tests d'efficience (favoris, spread, total) |
| `mlb/` | La batterie d'hypothèses + l'analyse de l'artefact run line |

⚠️ Les **données brutes ne sont pas incluses** (trop volumineuses, et parfois soumises à conditions). Le code est là pour la méthode, pas pour être rejoué tel quel.

---

## Une dernière chose

Si, après avoir lu ceci, vous pensez avoir trouvé un *vrai* avantage : tant mieux pour vous. Mais apportez un backtest walk-forward, une validation sur plusieurs saisons, et des cotes réalistes. 

Sinon, ce n'est pas un avantage. C'est un mirage. Et les mirages, j'ai appris à les reconnaître. 🦁