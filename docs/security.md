# Security notes

Este projeto e publico e usa apenas dados sinteticos. Ele foi desenhado para demonstrar boas praticas basicas de operacao Linux, nao para expor um servico em producao na internet.

## Principios aplicados

- Nao rodar como root.
- Usar usuario e grupo dedicados.
- Manter configuracao fora do codigo.
- Nao versionar credenciais.
- Restringir escrita ao diretorio necessario.
- Evitar `chmod 777`.
- Validar variaveis de ambiente.
- Nao executar shell a partir de input de usuario.
- Fazer bind em `127.0.0.1` por padrao.

## systemd hardening

O unit file inclui:

- `NoNewPrivileges=true`;
- `PrivateTmp=true`;
- `ProtectSystem=strict`;
- `ProtectHome=true`;
- `ReadWritePaths=/var/lib/portfolio-service`.

Essas diretivas reduzem superficie de escrita e acesso do processo.

## Arquivo de ambiente

`/etc/portfolio-service/portfolio-service.env` deve ter permissao `0640` e grupo `appsvc`.

Este laboratorio nao precisa de senhas, tokens ou chaves. Se uma adaptacao futura exigir segredo, use secret manager ou mecanismo externo do ambiente, nunca commit no Git.

## Rede

Padrao:

```text
APP_HOST=127.0.0.1
```

Nao exponha em `0.0.0.0` sem proxy, TLS, autenticacao e revisao de threat model.
