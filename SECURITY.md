# Security Policy

Este repositorio e um laboratorio publico de operacao Linux com dados sinteticos.

## Escopo

Reporte problemas relacionados a:

- credenciais versionadas por engano;
- permissoes inseguras;
- comandos shell inseguros;
- configuracao `systemd` que aumente privilegios sem necessidade;
- validacao incorreta de variaveis de ambiente.

## Fora de escopo

- endpoints, clientes, logs ou dados corporativos reais;
- deploy cloud;
- exposicao publica do servico;
- hardening completo para producao.

## Boas praticas esperadas

- Nao publicar tokens, senhas, cookies, IPs privados reais ou nomes internos.
- Usar usuario sem root para executar o servico.
- Manter segredos fora do repositorio.
- Revisar scripts antes de executar com `sudo`.

## Contato

Abra uma issue publica sem incluir segredo. Se o problema envolver credencial, revogue a credencial antes de comentar no GitHub.
