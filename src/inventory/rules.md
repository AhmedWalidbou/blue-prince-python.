# Inventory — Règles fonctionnelles

## 1) Objet du document
Ce document décrit les règles de l’inventaire utilisées dans notre jeu (état initial, invariants, ressources, objets, actions permises, conditions d’échec, cas limites). Il sert de référence pour l’implémentation et permet au reste de l’équipe de comprendre l’API sans lire le code.

## 2) État initial
- steps = 70
- gold = 0
- gems = 2
- keys = 0
- dice = 0
- permanents (flags) : shovel=False, hammer=False, lockpick=False, detector=False, rabbit_foot=False

## 3) Invariants
- Aucune ressource ne devient négative.
- Chaque opération est atomique (si la précondition n’est pas satisfaite, rien ne change).
- Les permanents sont idempotents (les obtenir à nouveau n’a pas d’effet secondaire).
- Après un déplacement, si steps == 0 ⇒ défaite.

## 4) Ressources et objets
- Consommables : steps, gold, gems, keys, dice.
- Permanents (bool) : shovel, hammer, lockpick, detector, rabbit_foot.
- Nourriture (gagne des steps) :
  - apple +2, banana +3, cake +10, sandwich +15, meal +25.

## 5) Gagner ces ressources
- Steps : en mangeant (valeurs fixes ci-dessus).
- Gold / Gems / Keys / Dice : trouvés dans pièces, coffres, casiers, emplacements à creuser (selon nos tables de butin).
- Permanents : trouvables plus rarement via certaines pièces/loots.
- Modificateurs probabilistes (interprétés hors inventaire) :
  - detector=True ⇒ +probabilité de trouver keys/gold.
  - rabbit_foot=True ⇒ +probabilité globale de trouver des objets (dont permanents).

## 6) Dépenses / actions (règles)
- Déplacement : steps -= 1 ; si steps == 0 ⇒ défaite.
- Manger : ajoute le gain de l’aliment aux steps.
- Ouvrir porte :
  - Niveau 0 : gratuit.
  - Niveau 1 : 1 clé OU lockpick (si lockpick ⇒ 0 clé dépensée).
  - Niveau 2 : 1 clé obligatoire (lockpick ignoré).
- Tirage de pièce (coût) : gems -= cost (le système garantit ≥ 1 option à coût 0).
- Relancer un tirage : dice -= 1 (si dice > 0).
- Coffre : 1 clé OU hammer (dans ce cas 0 clé) → puis loot (géré ailleurs).
- Casier : 1 clé → loot.
- Creuser : shovel requis → loot.

## 7) Conditions de défaite
- steps == 0.
- Aucune progression possible (ex. toutes issues exigent des clés et keys == 0). Cette condition est évaluée par la logique de jeu, en lisant l’inventaire.

## 8) API prévue (contrat)
Consultation : is_alive(), has_keys(n), has_gems(n), has_dice(n), has_perm(name)  
Atomiques : gain_steps(n), lose_step(), try_spend_keys(n), try_spend_gems(n), try_use_dice(n), unlock(name)  
Composées : eat(food), try_open_door(level), try_pay_room_cost(cost), try_reroll(), try_open_chest(), try_open_locker(), try_dig()

Chaque try_* retourne un résultat (OK / FAIL_xxx / DEAD) et ne viole jamais les invariants.

## 9) Cas limites
- Action sans ressource (ex. reroll sans dé) ⇒ échec, aucun changement.
- lockpick ne fonctionne pas pour les portes niveau 2.
- hammer agit uniquement sur les coffres (pas sur portes/casiers).
- shovel est un prérequis pour creuser (pas de consommation).
- Re-ramasser un permanent déjà possédé ⇒ aucun effet.

## 10) Exemples rapides
- 70 → move → 69 → sandwich (+15) → 84.
- Porte N1 sans clé et lockpick=True ⇒ OK, pas de clé consommée.
- Porte N2 avec lockpick=True mais 0 clé ⇒ refus.
- Gems=2, cost=3 ⇒ refus ; cost=2 ⇒ OK (gems=0).
- hammer=True, keys=0 ⇒ coffre OK ; hammer=False, keys=0 ⇒ refus.
