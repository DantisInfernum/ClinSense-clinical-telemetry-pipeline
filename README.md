# ClinSense — Pipeline de Telemetria Clinica (Caminho B)

- **Caminho escolhido:** B — LocalStack + Docker Compose
- **Personalizacao do grupo:** Cidade: `Maua` | Oferente externo: `(d) Empregador (industria, NR-7)` | Paciente anomalo: `P432`

## Como executar
1. Suba os containers e gere as senhas locais automaticamente:
   `./scripts/up.sh`
2. Aplique a infraestrutura no LocalStack:
   `cd terraform && terraform init && terraform apply -auto-approve && cd ..`
3. Inicie a bridge paralela e o simulador em terminais separados:
   `python bridge/bridge.py` e `python simulador/simulador.py`
4. Para encerrar e limpar todos os volumes:
   `./scripts/down.sh`

## Log imutavel para replay
Caso o algoritmo do detector mude amanha e seja necessario recalcular 6 meses de historico, o **object store (MinIO / S3)** faz o papel de log imutavel de eventos brutos em JSON particionado (`year/month/day/hour`). O DynamoDB Streams sozinho nao serve para esse replay porque retem alteracoes por apenas 24 horas, impossibilitando o reprocessamento historico de longo prazo.

## Nota de autoria
Usamos assistencia de IA generativa para estruturar os arquivos iniciais de Docker Compose, scripts bash, Terraform para LocalStack e o esqueleto da bridge e do simulador em Python. O grupo revisou manualmente todas as portas vinculadas a `127.0.0.1`, a geracao dinamica de senhas via `openssl rand` fora do repositorio, o codigo do paciente anomalo `P432` e os criterios de TTL nas tabelas DynamoDB.
