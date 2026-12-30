# BankMark

## Sujet du projet

Traitement et analyse du jeu de données **UCI Bank Marketing** en Python **sans Pandas**, en s'appuyant uniquement sur la bibliothèque standard et **NumPy**. Le pipeline gère le chargement de fichiers CSV ou d'archives ZIP (y compris imbriquées), la validation métier via `codebook.txt`, la journalisation des rejets, la comparaison de moteurs statistiques (`boucles` vs `numpy`) et l'export de rapports exploitables.

## Objectifs

* Valider et structurer les contacts à partir du dictionnaire de variables `donnees/codebook.txt` (en conservant les `unknown` comme valeurs manquantes et non comme des rejets).
* Convertir les variables numériques de référence en matrices NumPy (`X` et `y`) avec des garde-fous sur les tableaux vides ou incomplets.
* Vérifier l'égalité numérique entre le moteur en boucles pures et le moteur vectorisé NumPy, puis mesurer l'accélération obtenue.
* Exposer un point d'entrée CLI (`bankmark.cli`) produisant des exports JSON/CSV et un journal de rejets.
* Maintenir une suite de tests unitaires `pytest` couvrant les parseurs, moteurs, archives ZIP, rejets et CLI.

## Exécution (PowerShell)

Depuis la racine du projet (`Projet16BANKMARK`) :

```powershell
# Analyse sur le CSV complet avec le moteur NumPy
python -m bankmark.cli `
  --source donnees/bank-full.csv `
  --codebook donnees/codebook.txt `
  --moteur numpy `
  --sortie-json sorties/rapport_numpy.json `
  --sortie-csv sorties/contacts_numpy.csv `
  --log sorties/rejets.log

# Chargement depuis l'archive ZIP avec chronométrage des moteurs
python -m bankmark.cli --source "donnees/bank+marketing/bank.zip" --membre bank.csv --chronometrer

# Contrôle des rejets sur l'échantillon corrompu
python -m bankmark.cli `
  --source donnees/echantillon_corrompu.csv `
  --membre echantillon_corrompu.csv `
  --sortie-json sorties/rapport_corrompu.json `
  --sortie-csv sorties/contacts_corrompu.csv `
  --log sorties/rejets_corrompu.log
```

## Test

Commande de test depuis la racine du projet

```powershell

python -m pytest -v

```

## Sorties générées

* Rapport JSON (sorties/rapport.json ou chemin passé à --sortie-json) : effectif total, répartition Oui/Non, taux de souscription, top 3 professions, taux par mois trié, statistiques de solde, contrôle qualité, corrélations et chronométrage éventuel.

* CSV lisible (sorties/contacts_lisibles.csv ou chemin passé à --sortie-csv) : export encodé en UTF-8 avec séparateur ; et libellés traduits depuis codebook.txt.

* Journal des rejets (sorties/rejets.log ou chemin passé à --log) : trace des lignes rejetées (numéro de ligne et motif) ainsi que des erreurs bloquantes.

## Source des données

Moro, S., Rita, P. & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5K306 — Licence Creative Commons Attribution 4.0 (CC BY 4.0)[cite: 12].