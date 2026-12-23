# 🚕 NYC Taxi Graph Analytics

What can a month of taxi rides tell us about how Bronx neighborhoods connect? This project turns NYC yellow taxi records into a directed graph. Each taxi zone becomes a node, and each ride connects its pickup zone to its drop-off zone.

**Dataset:** March 2022 NYC yellow taxi trips  
**Graph:** 42 location nodes · 1,530 trip relationships  
**Built with:** Python · PyArrow · pandas · Neo4j · Graph Data Science · Docker

## 🗺️ From taxi records to a graph

The Python loader reads the Parquet dataset and keeps trips where both the pickup and drop-off zones are in the project's Bronx zone list. Trips must be longer than 0.1 miles and have a fare above $2.50.

Each qualifying ride becomes a `TRIP` relationship with four properties: distance, fare, pickup time, and drop-off time. Two rides between the same zones remain two distinct trips. A uniqueness constraint gives each zone a single `Location` node.

## 🔍 Exploring the network

| Question | How the project explores it |
| --- | --- |
| Which zones can I reach by following recorded trips from a starting zone? | Breadth-first search (BFS) traverses trips in the pickup-to-drop-off direction, with a specified destination as its target. |
| Which zones rank highest or lowest in the trip network? | Weighted PageRank scores zones using either trip distance or fare, so the same network can be analyzed with two different weighting choices. |

## 📂 Project files

| File | Purpose |
| --- | --- |
| [Dockerfile](./Dockerfile) | Sets up Neo4j and the Graph Data Science library in a container. |
| [data_loader.py](./data_loader.py) | Filters taxi records and creates the location nodes and trip relationships. |
| [interface.py](./interface.py) | Provides the Python methods for BFS and weighted PageRank. |

## 📊 Try a query

Which pickup and drop-off pairs had the most recorded trips? Run this in Neo4j Browser after loading the data:

~~~cypher
MATCH (pickup:Location)-[trip:TRIP]->(dropoff:Location)
RETURN pickup.name AS pickup_zone,
       dropoff.name AS dropoff_zone,
       count(trip) AS trips
ORDER BY trips DESC, pickup_zone, dropoff_zone
LIMIT 10
~~~

[View the project board](https://github.com/users/dsomani3-rgb/projects/4) · [Back to Data Processing at Scale](../)
