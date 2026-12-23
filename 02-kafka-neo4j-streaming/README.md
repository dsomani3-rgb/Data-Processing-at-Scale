# 🚕 NYC Taxi Streaming Pipeline

How does a taxi ride become a relationship in a graph? This project streams NYC yellow taxi records through Apache Kafka and writes each trip into Neo4j, connecting its pickup and drop-off locations.

## 📡 How the pipeline works

1. A Python producer reads the March 2022 NYC yellow taxi dataset, filters for qualifying Bronx trips, and sends each trip to the `nyc_taxicab_data` Kafka topic.
2. Kafka Connect consumes the events and passes them to the Neo4j sink connector.
3. Neo4j represents pickup and drop-off locations as `Location` nodes connected by a directed `TRIP` relationship. Each relationship records the fare and distance.

## ⚙️ Deployment

The pipeline runs on a local Minikube cluster. These four files configure its components:

| File | Purpose |
| --- | --- |
| [zookeeper-setup.yaml](./zookeeper-setup.yaml) | Deploys ZooKeeper for Kafka broker coordination. |
| [kafka-setup.yaml](./kafka-setup.yaml) | Deploys Kafka and configures separate addresses for the producer on the host and the connector inside the cluster. |
| [neo4j-values.yaml](./neo4j-values.yaml) | Configures the Neo4j Helm deployment, persistent storage, and Graph Data Science plugin. |
| [kafka-neo4j-connector.yaml](./kafka-neo4j-connector.yaml) | Deploys the Kafka Connect worker using the ARM64 connector image for Apple Silicon. |

## ✅ Results

- **1,530 qualifying trips** streamed from a source dataset of **3,627,882 records**.
- **All 5 sampled Kafka events** matched trips in Neo4j, including their fares and distances.
- **100/100 on the published course tester**, covering infrastructure, connectivity, data preparation, and end-to-end ingestion.

The original run also used the course-supplied producer, Neo4j Service manifest, tester, and March 2022 taxi dataset.
