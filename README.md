# Atelier de presets Tone Master Pro

Une page web pour créer, modifier et exporter des presets `.preset` pour le Fender Tone Master Pro.

- **Proposer un preset avec l'IA** : décris un morceau ou un son, indique ta guitare et ton micro. Claude (Anthropic) ou Gemini (Google) propose la chaîne de blocs, les réglages et les footswitches.
- **Importer** un `.preset` exporté depuis Pro Control et le modifier.
- **Éditer la chaîne** : ajouter un bloc parmi ~290 modèles du TMP, couper ou activer, déplacer, supprimer, régler les knobs, nommer les footswitches.
- **Exporter** le `.preset`, puis l'importer dans Pro Control (ordinateur). Il va dans le premier emplacement vide.

## Utilisation

Ouvre `index.html` dans Chrome, Edge ou Firefox (double-clic suffit, aucun serveur nécessaire).

Pour l'IA, clique sur **Connecter une IA** : la fenêtre explique en 3 étapes comment créer et coller ta clé.
- une clé Claude, créée sur https://console.anthropic.com (modèle par défaut `claude-opus-5-5`) ;
- ou une clé Gemini, créée sur https://aistudio.google.com (modèle par défaut `gemini-flash-latest`).

La clé reste dans le `localStorage` de ton navigateur et n'est envoyée qu'à l'API du fournisseur choisi. Ne l'utilise pas sur un ordinateur partagé, et ne mets jamais ta clé dans le dépôt.

## Corriger un preset

Sous la chaîne, décris ce qui ne va pas une fois le preset essayé sur le TMP (« trop saturé », « pas assez de basses »…) et clique sur **Corriger le preset** : l'IA reçoit le preset actuel et ta remarque, et renvoie une version corrigée. « Annuler la correction » remet la version précédente.

## Liste de morceaux

Le bouton **Liste de morceaux** crée un preset par morceau (un titre par ligne) pour la guitare choisie. Chaque preset peut être ouvert dans l'éditeur ou téléchargé seul, ou tous ensemble dans un `.zip`. Compte un appel à l'IA par morceau.

## Mes guitares

Le bouton **Mes guitares** enregistre tes guitares : nom, code de 3 caractères, type et modèle des micros. Choisis la guitare avant de demander un preset : l'IA en tient compte, et le code est ajouté devant le nom du preset (par exemple `STR_FIRE`).

La liste est gardée dans le navigateur. « Sauvegarder la liste » télécharge un fichier `mes-guitares.json` ; « Restaurer » le recharge, par exemple sur un autre ordinateur.

## Format `.preset`

Un fichier `.preset` est le JSON compact du preset, passé par un XOR avec la clé répétée `JLD`. Le décodage vient du projet open source [TMP Companion](https://github.com/pcavadas/tmp-companion) (licence MIT, voir `THIRD_PARTY_LICENSE_tmp-companion.txt`), d'où viennent aussi le catalogue des blocs et les noms de réglages vérifiés.

Limites connues :
- Fender ne documente pas les noms de réglages de chaque modèle. Seuls ~35 blocs (marqués « réglages ») ont des noms vérifiés sur de vrais presets. Les autres sont ajoutés avec leurs valeurs d'usine, à régler sur l'appareil.
- Firmware de référence : 1.8.58. Un preset refusé par l'appareil se charge comme un preset vide, sans rien effacer.

## Script en ligne de commande

`tools/tmp_preset.py` génère un `.preset` à partir d'une recette JSON (exemple : `tools/fire-hendrix.json`) et décode un `.preset` existant :

```
python3 tools/tmp_preset.py tools/fire-hendrix.json FIRE.preset
python3 tools/tmp_preset.py --decode FIRE.preset
```

Projet indépendant, non affilié à Fender. À utiliser avec ton propre appareil et tes propres presets.
