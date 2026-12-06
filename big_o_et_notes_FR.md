# Analyse de complexité (Big O) — `Combat.trier_par_initiative()`

*(Rapora eklenecek kısa bölüm — Fransızca)*

## Le code analysé

```python
def trier_par_initiative(self):
    n = len(self.ordre)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if self.ordre[j] < self.ordre[j + 1]:
                gecici = self.ordre[j]
                self.ordre[j] = self.ordre[j + 1]
                self.ordre[j + 1] = gecici
```

Cette méthode trie la liste des combattants (héros + monstres) par ordre
décroissant d'initiative à l'aide d'un **tri à bulles**. Soit *n* le nombre
de combattants.

## Calcul

- `n = len(self.ordre)` : une opération, **O(1)**.
- La boucle externe s'exécute **n − 1** fois.
- Pour chaque valeur de *i*, la boucle interne s'exécute **n − 1 − i** fois.
- Le corps de la boucle interne (une comparaison `<`, qui appelle `__lt__`,
  puis au plus trois affectations) coûte un temps constant **O(1)**.

Nombre total de comparaisons :

(n − 1) + (n − 2) + … + 2 + 1 = n(n − 1) / 2 = n²/2 − n/2

On garde le terme dominant et on supprime les constantes :

**T(n) = O(n²)**

- **Pire cas** (liste triée dans l'ordre croissant) : n(n − 1)/2 comparaisons
  et autant d'échanges → **O(n²)**.
- **Meilleur cas** (liste déjà triée) : aucun échange, mais toujours
  n(n − 1)/2 comparaisons → **O(n²)** aussi, car notre version ne s'arrête pas
  plus tôt.
- **Mémoire** : une seule variable temporaire (`gecici`) → **O(1)**. Le tri se
  fait sur place.

## Remarque

Dans notre démo, *n* = 5 (2 héros + 3 monstres), soit 10 comparaisons, donc la
méthode est très rapide. Pour de grandes listes, la fonction `sorted()` de
Python (Timsort, **O(n log n)**) serait plus efficace. Nous avons choisi le tri
à bulles pour montrer l'algorithme pas à pas.
