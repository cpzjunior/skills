| 🇺🇸 [en](CONTRIBUTING.md) | 🇧🇷 [pt-BR](CONTRIBUTING.pt-BR.md) | 🤖 [ai](CONTRIBUTING.ai.md) |
|---|---|---|

# Contribuindo

Contribuições são bem-vindas: correções, instruções mais claras, lições aprendidas em
projetos reais e skills novas.

## Issues

Use as issues para relatar uma skill que confunde o agente ou discutir mudanças relevantes. Descreva a tarefa, o agente usado e o que deu errado.

## Pull Requests

Mantenha os pull requests focados e explique o que mudou e por quê. Proponha uma skill ou
um domínio novo direto num pull request, descrevendo a tarefa que ele cobre.

## Diretrizes para Skills

* Cada skill é uma pasta com um `SKILL.md`; o `name` do frontmatter é igual ao nome da
  pasta, em minúsculas com hífens.
* A `description` diz o que a skill faz e quando usá-la: é por ela que o agente escolhe.
* Um domínio é um roteador: o `SKILL.md` dele tem só o frontmatter, uma instrução e uma
  tabela de skills. A `description` cobre o domínio inteiro, porque é por ela que o agente o
  escolhe.
* Regras, princípios e exemplos ficam nas skills dentro do domínio; registre cada skill na
  tabela.
* Escreva para agentes: instruções curtas e diretas, com o porquê das regras, sem caminhos
  pessoais nem detalhes de uma máquina específica.
* Prefira lições comprovadas em projetos reais e coloque o link quando forem públicos. Cada
  skill guarda suas lessons learned em `references/lessons-learned.md`, lido depois do
  `SKILL.md` e antes de começar.
* Deixe no `SKILL.md` só o que todo uso precisa; o que só alguns usos precisam vai para
  `references/`.
* Atualize o README (em todos os idiomas) só ao adicionar ou renomear um domínio; as skills
  são listadas apenas na tabela do domínio.

## Discussões

Diferentes perspectivas são bem-vindas. Critique ideias, não pessoas.

## Licença

Ao contribuir, você concorda que suas contribuições poderão ser distribuídas sob a
[licença CC BY 4.0](LICENSE) do projeto.
