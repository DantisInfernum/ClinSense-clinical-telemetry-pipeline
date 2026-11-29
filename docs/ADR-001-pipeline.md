# ADR-001: Escolha do Caminho B e Pipeline Streaming -> JSON + NoSQL Quente

## Contexto
A ClinSense Fisio Center (unidade Maua) monitora pacientes cronicos em domicilio com publicacao de BPM e SpO2 a cada 5 segundos, exigindo latencia menor que 30s para alertas criticos (como no paciente P432), retencao historica de 24 meses para auditoria e consultas analiticas ad-hoc sem travar a ingestao. O projeto precisa validar a arquitetura ponta a ponta sem risco financeiro ao grupo.

## Decisao
Adotamos o **Caminho B (LocalStack + Docker Compose + Mosquitto + MinIO + DuckDB)** com duas pipelines paralelas: buffer gerenciado (Firehose -> JSON cru particionado por `year/month/day/hour` no MinIO) para camada fria e funcao Lambda gravando em DynamoDB com TTL (24h quente / 30d alertas) e notificando via SNS, em vez de operar um cluster Kafka com conversao para Parquet.

1. **Custo e risco financeiro:** O ambiente emulado localmente em Docker elimina qualquer risco de cobranca acidental ou estouro de cota em nuvem.
2. **Ausencia de Free Tier em KDS e Timestream:** Na AWS, Kinesis Data Streams e Amazon Timestream nao possuem camada gratuita permanente, tornando Firehose + DynamoDB com TTL muito mais viaveis para o ciclo de vida do laboratorio.
3. **Lock-in de cloud:** A descontinuacao do GCP IoT Core em 2023 mostrou o risco de depender de brokers proprietarios. Usar MQTT padrao (Mosquitto), API S3 (MinIO) e Terraform reduz o acoplamento e facilita migracao futura.
4. **Aderencia aos requisitos:** Mesmo em emulacao local, a arquitetura valida o particionamento temporal, o TTL no NoSQL, o disparo de alertas em menos de 30s e consultas SQL diretas sobre JSON via DuckDB.

## Consequencias
- **Positivas:** Custo zero, ambiente reprodutivel com `./scripts/up.sh` e teardown limpo com `./scripts/down.sh`, alem de separacao clara entre camada quente (TTL curto) e fria (auditoria).
- **Limitacoes:** Emulacao local nao mede latencia real de rede WAN nem escalabilidade de dezenas de milhares de conexoes simultaneas, exigindo validacao em ambiente produtivo antes de ir ao ar.
