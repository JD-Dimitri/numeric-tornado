# Workflow Git

## Branches

```text
main        version stable, toujours exécutable, taggée (v0.1.0, v0.2.0…)
develop     intégration des fonctionnalités terminées
feature/*   une fonctionnalité = une branche (ex. feature/cyclostrophic-pressure)
```

Cycle :

```bash
git switch develop
git switch -c feature/convergence-field
# ... coder + tester ...
git commit -m "feat: add radial convergence field"
git switch develop
git merge --no-ff feature/convergence-field
# quand un MVP est complet :
git switch main && git merge --no-ff develop && git tag v0.2.0
```

## Messages de commit (Conventional Commits)

| Préfixe | Usage |
|---|---|
| `feat:` | nouvelle fonctionnalité |
| `fix:` | correction de bug |
| `test:` | ajout / modification de tests |
| `docs:` | documentation |
| `refactor:` | restructuration sans changement de comportement |
| `chore:` | configuration, outillage |
| `perf:` | performance |

## Historique du MVP 0.1

```text
chore: initialize project
docs: add project specification
docs: add scientific documentation
feat: create 2D simulation grid
feat: add velocity field
feat: add rankine, solid body and gaussian vortex models
feat: compute vorticity, divergence and circulation
feat: add diagnostics and resolution guard
feat: visualize velocity field, vorticity and streamlines
test: add grid, vortex and vorticity tests
```

Tag : `v0.1.0` sur `main` ; branche `develop` créée au même point.

## Avant chaque commit

```bash
cd simulation
pytest
ruff check src tests
```
