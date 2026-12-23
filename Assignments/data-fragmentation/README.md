# 🗂️ Data Fragmentation with PostgreSQL

When a new row arrives, which table should store it? This assignment explores two ways to answer that question using subreddit records. **Range partitioning** groups rows by a column’s value. **Round-robin partitioning** spreads rows across tables to keep their sizes balanced.

**Course:** CSE 511 · Data Processing at Scale · Arizona State University  
**Built with:** Python · PostgreSQL · psycopg2 · PL/pgSQL

## 📥 From CSV to PostgreSQL

The Python loader reads column names and data types from `headers.json`, creates the source table, and bulk-loads `subreddits.csv` using PostgreSQL’s `COPY` command. Both partitioning strategies start from that same source table, making it possible to compare how they organize the same records.

## 🔀 Two ways to split the data

| | Range partitioning | Round-robin partitioning |
|---|---|---|
| **Initial load** | Calculates equal-width intervals from the minimum and maximum values of a chosen column. PostgreSQL routes each row to the matching interval. | Numbers the source rows and uses the row number modulo the partition count to distribute them across child tables. |
| **New inserts** | PostgreSQL uses the row’s partition-key value to select the matching partition. | A `BEFORE INSERT` trigger counts the rows in each child table and sends the new row to the one with the fewest records. |
| **Trade-off** | Related values stay together, but a popular range can hold far more rows than its neighbors. | Row counts stay balanced, but finding a particular value may require checking several child tables. |

## 🔎 A closer look at an insert

Suppose the round-robin child tables contain **4, 4, and 3 rows**. The next insert into the parent goes to the third child, bringing all three to **4 rows each**. If several children tie for the smallest count, the trigger chooses the lowest-numbered one. This keeps the routing rule predictable, though counting every child adds work to each insert.

## 📂 Files

| File | Purpose |
|---|---|
| [fragmentation.py](./fragmentation.py) | Loads the dataset, builds range and round-robin partitions, and defines the trigger for new inserts. |
| [headers.json](./headers.json) | Defines the column names and PostgreSQL data types used to create the tables. |

[← Back to Data Processing at Scale](../../)
