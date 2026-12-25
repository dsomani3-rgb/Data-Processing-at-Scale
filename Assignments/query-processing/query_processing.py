# Dhanashree Somani
# ASU ID : 1239782599

# Import required libraries
import psycopg2
import psycopg2.extras
import json
import csv
import math 
from psycopg2 import sql

# Lets define some of the essentials
# We'll define these as global variables to keep it simple
username = "postgres"
password = "postgres"
dbname = "fragmentation"
host = "127.0.0.1"



def point_query(parent_partition_table_name, utc_val, save_table_name, connection):
    """
    Use this function to perform a point query on the given table. 
    The table input is either range (range_part) or round-roublin (rrobin_part) partitioned.
    The output should be saved in a table with the name "save_table_name".
    Make sure the ouptu is stored in asc order

    Args:
        parent_partition_table_name (str): The name of the table containing the partitions to be queried.
        utc_val (str): The UTC value to be queried.
        save_table_name (str): The name of the table where the output is to be saved.
        connection: The database connection object.
    """

    # TODO: Implement code to insert data here
    
    cursor = connection.cursor()

    try:
        cursor.execute(
            sql.SQL("DROP TABLE IF EXISTS {}").format(
                sql.Identifier(save_table_name.lower())
            )
        )

        query = sql.SQL("""
            CREATE TABLE {} AS
            SELECT *
            FROM {}
            WHERE created_utc = %s
            ORDER BY created_utc ASC
        """).format(
           sql.Identifier(save_table_name.lower()),
            sql.Identifier(parent_partition_table_name)
        )

        cursor.execute(query, (utc_val,))
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()




def range_query(parent_partition_table_name, utc_min_val, utc_max_val, save_table_name, connection):
    """
    Use this function to perform a range query on the given table. 
    The table is either range (range_part) or round-roublin (rrobin_part) partitioned.
    The output should be saved in a table with the name "save_table_name".
    Make sure the ouptu is stored in asc order

    Args:
        parent_partition_table_name (str): The name of the table containing the partitions to be queried.
        utc_min_val (str): The minimum UTC value to be queried.
        utc_max_val (str): The maximum UTC value to be queried.
        save_table_name (str): The name of the table where the output is to be saved.
        connection: The database connection object.
    """

    # TODO: Implement code to insert data here

    cursor = connection.cursor()

    try:
        cursor.execute(
            sql.SQL("DROP TABLE IF EXISTS {}").format(
                sql.Identifier(save_table_name.lower())
            )
        )

        query = sql.SQL("""
            CREATE TABLE {} AS
            SELECT *
            FROM {}
            WHERE created_utc > %s
              AND created_utc <= %s
            ORDER BY created_utc ASC
        """).format(
            sql.Identifier(save_table_name.lower()),
            sql.Identifier(parent_partition_table_name)
        )

        cursor.execute(query, (utc_min_val, utc_max_val))
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()

    
