# Linux setup

Este guia descreve um setup Linux pratico para operar o servico como aplicacao de sistema, sem publicar credenciais e sem usar permissoes amplas.

## Pacotes esperados

Em uma distribuicao Debian/Ubuntu:

```bash
sudo apt update
sudo apt install -y python3 python3-venv curl
```

Ferramentas uteis para diagnostico:

```bash
sudo apt install -y procps iproute2
```

`systemd` precisa estar disponivel para a instalacao como servico. Em containers simples ou alguns ambientes WSL, use o modo local/demo.

## Usuario dedicado

O instalador usa por padrao:

- usuario: `appsvc`;
- grupo: `appsvc`;
- home/instalacao: `/opt/portfolio-service`;
- dados gravaveis: `/var/lib/portfolio-service`;
- ambiente: `/etc/portfolio-service/portfolio-service.env`.

Conceito manual equivalente:

```bash
sudo groupadd --system appsvc
sudo useradd --system --gid appsvc --home-dir /opt/portfolio-service --shell /usr/sbin/nologin appsvc
```

## Permissoes

O principio e simples:

- codigo e virtualenv ficam em `/opt/portfolio-service`;
- arquivo de ambiente pertence a `root:appsvc` com modo `0640`;
- dados pertencem a `appsvc:appsvc` com modo `0750`;
- nada usa `chmod 777`.

Exemplos conceituais:

```bash
sudo install -d -o appsvc -g appsvc -m 0750 /opt/portfolio-service
sudo install -d -o appsvc -g appsvc -m 0750 /var/lib/portfolio-service
sudo install -d -o root -g appsvc -m 0750 /etc/portfolio-service
```

## Validacao local sem systemd

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
./scripts/check.sh --demo
```

Isso valida o processo Python, health check e encerramento por SIGTERM em modo demo, mas nao substitui teste real de `systemd`.
