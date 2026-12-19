| 🇺🇸 [en](CONTRIBUTING.md) | 🇪🇸 [es](CONTRIBUTING.es.md) | 🇮🇹 [it](CONTRIBUTING.it.md) | 🇧🇷 [pt-BR](CONTRIBUTING.pt-BR.md) | 🤖 [ai](CONTRIBUTING.ai.md) |
|---|---|---|---|---|

# Contribuire

I contributi sono benvenuti: correzioni, istruzioni più chiare, lezioni imparate in
progetti reali e nuove skill.

## Issue

Usa le issue per segnalare una skill che confonde l'agente, proporre una nuova skill o
discutere modifiche importanti. Descrivi il compito, l'agente usato e cosa è andato storto.

## Pull Request

Mantieni le pull request mirate e spiega cosa è cambiato e perché. Per una nuova skill o un
nuovo dominio, apri prima una issue.

## Linee Guida per le Skill

* Ogni skill è una cartella con un `SKILL.md`; il `name` nel frontmatter è uguale al nome
  della cartella, in minuscolo con trattini.
* La `description` dice cosa fa la skill e quando usarla: l'agente sceglie in base a essa.
* Un dominio è un router: il suo `SKILL.md` contiene solo il frontmatter, un'istruzione e una
  tabella di skill. La sua `description` copre l'intero dominio, perché l'agente lo sceglie in
  base a essa.
* Regole, principi ed esempi vanno nelle skill all'interno del dominio; registra ogni skill
  nella tabella.
* Scrivi per gli agenti: istruzioni brevi e dirette, con il perché delle regole, senza
  percorsi personali né dettagli di una macchina specifica.
* Preferisci lezioni verificate in progetti reali e collegale quando sono pubbliche.
* Aggiorna l'indice del README (in tutte le lingue) quando aggiungi una skill.

## Discussioni

Prospettive diverse sono benvenute. Critica le idee, non le persone.

## Licenza

Contribuendo, accetti che i tuoi contributi possano essere distribuiti sotto la
[licenza CC BY 4.0](LICENSE) del progetto.
