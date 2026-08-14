# systemd

Arquivo principal: `deploy/systemd/portfolio-service.service`.

## Campos relevantes

- `User=appsvc` e `Group=appsvc`: o servico nao roda como root.
- `WorkingDirectory=/opt/portfolio-service`: diretorio controlado para o processo.
- `EnvironmentFile=/etc/portfolio-service/portfolio-service.env`: configuracao fora do codigo.
- `ExecStart=/opt/portfolio-service/.venv/bin/python -m linux_python_service_ops_lab`: entrada do servico Python.
- `Restart=on-failure` e `RestartSec=5`: reinicio apenas em falha.
- `KillSignal=SIGTERM`: encerramento limpo.
- `NoNewPrivileges=true`: reduz superficie de escalacao.
- `ProtectSystem=strict` e `ProtectHome=true`: restringem escrita em areas sensiveis.
- `ReadWritePaths=/var/lib/portfolio-service`: libera apenas o diretorio de dados.

## Comandos operacionais

```bash
sudo systemctl daemon-reload
sudo systemctl enable portfolio-service
sudo systemctl start portfolio-service
sudo systemctl status portfolio-service
sudo systemctl restart portfolio-service
sudo systemctl stop portfolio-service
```

## Logs

```bash
journalctl -u portfolio-service
journalctl -u portfolio-service -f
journalctl -u portfolio-service --since "10 minutes ago"
```

## Health checks

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/ready
```

## Limite da validacao atual

Se este projeto for validado apenas em Windows ou CI, nao afirmar que `systemd` foi executado em host real. O que pode ser validado em CI Ubuntu e:

- testes Python;
- sintaxe Bash;
- ShellCheck;
- modo demo do servico;
- health endpoint;
- encerramento do processo demo.
