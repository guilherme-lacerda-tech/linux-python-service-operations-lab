# Linux Python Service Operations Lab

Laboratorio operacional para demonstrar como executar, instalar, observar e diagnosticar uma aplicacao Python como servico Linux usando `systemd`, usuario dedicado, variaveis de ambiente, logs estruturados, health checks e automacao Bash segura.

Este projeto nasceu depois da Formacao Linux Fundamentals da DIO com um criterio simples: nao virar uma colecao de comandos soltos. O foco aqui e operacao defensavel de servico.

## Objetivo

Demonstrar, de forma pratica, como operar uma aplicacao Python em Linux:

- ambiente Python isolado com virtualenv;
- configuracao por variaveis de ambiente;
- usuario e grupo dedicados para o servico;
- permissoes com menor privilegio;
- unit file real de `systemd`;
- logs via `journalctl`;
- endpoints `/health` e `/ready`;
- diagnostico de processo, porta, ambiente e permissao;
- scripts Bash seguros para instalar, remover e checar o servico.

## Arquitetura

```mermaid
flowchart TD
    Client["Client / curl"] --> Host["Linux host"]
    Host --> Systemd["systemd unit"]
    Systemd --> Service["Python FastAPI service"]
    Service --> Health["/health and /ready"]
    Service --> Logs["stdout structured logs / journalctl"]
```

## Stack

- Python 3.11+
- FastAPI
- Uvicorn
- pytest + coverage
- Ruff
- Bash
- systemd
- ShellCheck em CI
- GitHub Actions
- CodeQL
- Dependabot

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m linux_python_service_ops_lab
```

Em outro terminal:

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/ready
```

## Executando localmente

O servico usa variaveis de ambiente para separar configuracao do codigo:

```bash
export APP_NAME=portfolio-service
export APP_ENV=local
export APP_HOST=127.0.0.1
export APP_PORT=8080
export APP_LOG_LEVEL=INFO
export APP_DATA_DIR=.local-data
export APP_REQUIRE_WRITABLE_DATA_DIR=false

python -m linux_python_service_ops_lab
```

Para uma demonstracao automatizada sem `systemd`:

```bash
./scripts/check.sh --demo
```

Saida esperada:

```text
Service: demo process running
Health: OK
Port: listening
Process: active
```

## Instalando como servico

O instalador foi escrito para hosts Linux com `systemd`. Ele cria usuario/grupo dedicados, instala um virtualenv em `/opt/portfolio-service`, configura um arquivo de ambiente em `/etc/portfolio-service/portfolio-service.env` e registra a unit `portfolio-service.service`.

Execute primeiro em modo seco:

```bash
sudo ./scripts/install.sh --dry-run
```

Depois revise os comandos e rode:

```bash
sudo ./scripts/install.sh
```

O script nao usa `chmod 777`, nao embute senhas e preserva arquivo de ambiente existente.

## systemd

Arquivo principal: `deploy/systemd/portfolio-service.service`

Comandos operacionais:

```bash
sudo systemctl daemon-reload
sudo systemctl enable portfolio-service
sudo systemctl start portfolio-service
sudo systemctl status portfolio-service
sudo systemctl restart portfolio-service
sudo systemctl stop portfolio-service
```

## Logs

O servico escreve logs estruturados em stdout, que o `systemd` envia para o journal:

```bash
journalctl -u portfolio-service
journalctl -u portfolio-service -f
journalctl -u portfolio-service --since "10 minutes ago"
```

## Health Check

`/health` indica que o processo HTTP esta vivo.

```bash
curl http://127.0.0.1:8080/health
```

`/ready` verifica se dependencias locais obrigatorias estao prontas. Quando `APP_REQUIRE_WRITABLE_DATA_DIR=true`, o diretorio definido em `APP_DATA_DIR` precisa existir e aceitar escrita pelo usuario do servico.

```bash
curl http://127.0.0.1:8080/ready
```

## Troubleshooting

Guia pratico: `docs/troubleshooting.md`

Cenarios cobertos:

- servico nao inicia;
- porta ocupada;
- variavel de ambiente faltando ou invalida;
- permissao negada;
- dependencia ausente;
- aplicacao encerrando com erro;
- health check falhando.

Comandos uteis:

```bash
systemctl status portfolio-service
journalctl -u portfolio-service -f
ss -ltnp | grep 8080
pgrep -af portfolio-service
ps -o pid,ppid,user,group,stat,cmd -p <pid>
kill -TERM <pid>
```

## Seguranca

Boas praticas demonstradas:

- execucao sem root;
- usuario `appsvc` dedicado;
- configuracao externa ao codigo;
- ausencia de credenciais no repositorio;
- menor privilegio no unit file;
- `NoNewPrivileges=true`;
- `ProtectSystem=strict`;
- `ProtectHome=true`;
- escrita limitada a `/var/lib/portfolio-service`;
- scripts com `set -euo pipefail`.

Mais detalhes em `SECURITY.md` e `docs/security.md`.

## Testes

```bash
python -m ruff check .
python -m pytest --cov=linux_python_service_ops_lab --cov-report=term-missing
bash -n scripts/*.sh
shellcheck scripts/*.sh
```

Observacao: ShellCheck roda no GitHub Actions em `ubuntu-latest`. Se nao estiver instalado localmente, a validacao local pode ficar limitada a testes Python e analise estatica dos scripts pelos testes.

## Limitacoes

- Este repositorio nao implementa AWS, Kubernetes, IA/LLM ou Terraform.
- A instalacao `systemd` nao deve ser executada em Windows.
- Em ambiente sem WSL/Linux com `systemd`, a validacao local fica restrita a Python, testes, conteudo dos scripts e modo demo em CI.
- O servico faz bind em `127.0.0.1` por padrao e nao deve ser exposto publicamente sem proxy, TLS e revisao de seguranca.
- Todos os dados e exemplos sao sinteticos.

## Roadmap

- Validar instalacao real em VM Linux com `systemd`.
- Adicionar exemplo de reverse proxy local quando houver necessidade real.
- Gerar um checklist de evidencias de operacao com logs e outputs.
- Avaliar deploy futuro em AWS somente depois da formacao AWS.
