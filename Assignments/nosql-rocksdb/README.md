# 🔑 NoSQL Key-Value Storage with RocksDB

How do you look up one field in a CSV record without reading the whole row? This assignment stores subreddit data in RocksDB using a separate key for each field. A key such as `<subreddit_id>_display_name` retrieves the subreddit’s name directly.

**Course:** CSE 511 · Data Processing at Scale · Arizona State University  
**Built with:** C++17 · RocksDB

## 🗃️ From CSV rows to keys

The loader reads the column names from the CSV header. For each row, it combines the subreddit ID with each column name to form a key, then stores the field value under that key. All fields from one row are written together in a RocksDB `WriteBatch`.

## 🔍 What the implementation supports

| Operation | How it works |
|---|---|
| Batch write | Writes all fields for one subreddit in a single batch. |
| Multi-key lookup | Fetches several keys with `MultiGet` and returns values in request order. A failed lookup leaves an empty string in that position. |
| Range scan | Seeks to a starting ID and collects display names up to an exclusive ending ID, using string ordering. |
| Key deletion | Removes one field by its full key. Other fields for the same subreddit keep their own keys. |

## 📂 Source files

- [assignment-nosql.cc](./assignment-nosql.cc) — CSV loading and RocksDB operations.
- [assignment-nosql.hpp](./assignment-nosql.hpp) — C++ declarations for the four operations.
- [csv.hpp](./csv.hpp) — CSV parser used by the loader.

[← Back to Data Processing at Scale](../../)
