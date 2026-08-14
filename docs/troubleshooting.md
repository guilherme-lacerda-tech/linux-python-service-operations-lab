# Troubleshooting

Este guia foca investigacao pratica. Comece pelo estado do servico, depois logs, porta, ambiente e permissoes.

## Servico nao inicia

```bash
systemctl status portfolio-service --no-pager
journalctl -u portfolio-service --since "10 minutes ago"
```

Verifique:

- unit file instalado em `/etc/systemd/system/portfolio-service.service`;
- virtualenv em `/opt/portfolio-service/.venv`;
- arquivo de ambiente em `/etc/portfolio-service/portfolio-service.env`;
- usuario `appsvc` existe.

## Porta ocupada

```bash
ss -ltnp | grep 8080
```

Se outro processo estiver usando a porta, altere `APP_PORT` no arquivo de ambiente e reinicie:

```bash
sudo systemctl restart portfolio-service
```

## Variavel de ambiente invalida

Sintomas comuns:

- `APP_PORT` fora de `1..65535`;
- `APP_REQUIRE_WRITABLE_DATA_DIR` diferente de `true/false`, `yes/no`, `on/off` ou `1/0`;
- `APP_LOG_LEVEL` fora de `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.

Comando:

```bash
sudo systemctl cat portfolio-service
sudo cat /etc/portfolio-service/portfolio-service.env
```

Nao coloque senhas nesse arquivo para este laboratorio.

## Permissao negada

Verifique owner, grupo e modo:

```bash
ls -ld /opt/portfolio-service
ls -ld /var/lib/portfolio-service
ls -l /etc/portfolio-service/portfolio-service.env
```

Esperado:

- `/opt/portfolio-service`: `appsvc:appsvc`, modo `0750`;
- `/var/lib/portfolio-service`: `appsvc:appsvc`, modo `0750`;
- environment file: `root:appsvc`, modo `0640`.

## Dependencia ausente

```bash
/opt/portfolio-service/.venv/bin/python -m pip check
/opt/portfolio-service/.venv/bin/python -m linux_python_service_ops_lab
```

Se a instalacao foi interrompida, rode novamente:

```bash
sudo ./scripts/install.sh
```

## Aplicacao crashando

```bash
journalctl -u portfolio-service -f
systemctl show portfolio-service -p Restart -p RestartUSec -p NRestarts
```

Se houver restart loop, pare o servico e corrija ambiente/permissoes:

```bash
sudo systemctl stop portfolio-service
```

## Health check falhando

```bash
curl -v http://127.0.0.1:8080/health
curl -v http://127.0.0.1:8080/ready
./scripts/check.sh
```

`/health` falhando indica problema de processo HTTP. `/ready` falhando geralmente aponta dependencia local, como diretorio de dados obrigatorio sem permissao.

## Processos e SIGTERM

```bash
pgrep -af portfolio-service
ps -o pid,ppid,user,group,stat,cmd -p <pid>
kill -TERM <pid>
```

Use `SIGTERM` antes de `SIGKILL`. O `systemd` tambem envia `SIGTERM` ao parar a unit.
