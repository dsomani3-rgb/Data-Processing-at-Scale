# 🔎 Query Processing on Partitioned Databases

How do you efficiently retrieve records when data is distributed across multiple partitions? This assignment explores point and range queries on partitioned PostgreSQL tables, building upon the concepts of data fragmentation.

**Course:** CSE 511 · Data Processing at Scale · Arizona State University  
**Built with:** Python · PostgreSQL · SQL · psycopg2

## 🎯 Objective

Explore query processing across two data partitioning strategies:

- **Range Partitioning:** Records are distributed based on column-value intervals.
- **Round-Robin Partitioning:** Records are distributed across partitions to balance data distribution.

## ⚙️ Query Operations

| Operation | Description |
|---|---|
| Point Query | Retrieves records matching a specific UTC timestamp. |
| Range Query | Retrieves records within a specified UTC timestamp interval. |
| Result Materialization | Stores query results in a designated PostgreSQL table. |
| Result Ordering | Produces results in ascending order. |

## 🔄 Query Processing Workflow

1. Connect to the PostgreSQL database.
2. Identify the partitioned source table.
3. Execute a point or range query.
4. Collect matching records.
5. Store the ordered results in a destination table.

## 🧠 Key Concepts

- Distributed database query processing
- Horizontal data partitioning
- SQL filtering and result ordering
- Relational database management
- Python and PostgreSQL integration
- Query processing across different partitioning strategies

## 📂 Project Files

| File | Purpose |
|---|---|
| [query_processing.py](./query_processing.py) | Point and range query functions. |
| [headers.json](./headers.json) | PostgreSQL table schema and column data types. |

## 🔗 Related Assignment

[Data Fragmentation with PostgreSQL](../data-fragmentation/) — explores the partitioning strategies used as the foundation for this assignment.

[← Back to Data Processing at Scale](../../)
