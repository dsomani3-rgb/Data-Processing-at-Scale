# Dhanashree Somani
# ASU ID:1239782599

import psycopg2
import psycopg2.extras
import json
import csv
import math 

username = "postgres"
password = "postgres"
dbname = "fragmentation"
host = "127.0.0.1"


def get_open_connection():
    """
    Connect to the database and return connection object
    
    Returns:
        connection: The database connection object.
    """

    return psycopg2.connect(f"dbname='{dbname}' user='{username}' host='{host}' password='{password}'")



def load_data(table_name, csv_path, connection, header_file):
    """
    Create a table with the given name and load data from the CSV file located at the given path.
    """

    cursor = connection.cursor()

    with open(header_file) as json_data:
        header_dict = json.load(json_data)

    table_rows_formatted = ", ".join(
        f"{header} {header_type}"
        for header, header_type in header_dict.items()
    )

    create_table_query = f'''
        CREATE TABLE IF NOT EXISTS {table_name} (
            {table_rows_formatted}
        )
    '''

    cursor.execute(create_table_query)
    connection.commit()

    with open(csv_path, 'r', encoding='utf-8') as csv_file:
        cursor.copy_expert(
            f"COPY {table_name} FROM STDIN WITH (FORMAT CSV, HEADER TRUE)",
            csv_file
        )

    connection.commit()
    cursor.close()




def range_partition(data_table_name, partition_table_name, num_partitions, header_file, column_to_partition, connection):
    """
    Partition the data using PostgreSQL range partitioning.
    """

    cursor = connection.cursor()
    with open(header_file) as json_data:
        header_dict = json.load(json_data)

    table_rows_formatted = ", ".join(
        f"{header} {header_type}"
        for header, header_type in header_dict.items()
    )

    create_parent_query = f'''
        CREATE TABLE {partition_table_name} (
            {table_rows_formatted}
        )
        PARTITION BY RANGE ({column_to_partition});
    '''

    cursor.execute(create_parent_query)

    cursor.execute(
        f"SELECT MIN({column_to_partition}), MAX({column_to_partition}) "
        f"FROM {data_table_name};"
    )

    min_val, max_val = cursor.fetchone()

    partition_gap = math.ceil(
        (max_val - min_val + 1) / num_partitions
    )

    for i in range(num_partitions):
        lower_bound = min_val + i * partition_gap
        upper_bound = min_val + (i + 1) * partition_gap

        create_partition_query = f'''
            CREATE TABLE {partition_table_name}{i}
            PARTITION OF {partition_table_name}
            FOR VALUES FROM ({lower_bound})
            TO ({upper_bound});
        '''

        cursor.execute(create_partition_query)

    cursor.execute(
        f"INSERT INTO {partition_table_name} "
        f"SELECT * FROM {data_table_name};"
    )

    connection.commit()
    cursor.close()



def round_robin_partition(data_table_name, partition_table_name, num_partitions, header_file, connection):
    """
    Partition the data using a round-robin approach with
    PostgreSQL table inheritance and a BEFORE INSERT trigger.
    """

    cursor = connection.cursor()

    with open(header_file) as json_data:
        header_dict = json.load(json_data)

    table_rows_formatted = ", ".join(
        f"{header} {header_type}"
        for header, header_type in header_dict.items()
    )

    column_names = ", ".join(header_dict.keys())

    # 1. Create the parent table
    create_parent_query = f'''
        CREATE TABLE {partition_table_name} (
            {table_rows_formatted}
        );
    '''
    cursor.execute(create_parent_query)

    # 2. Create child tables using INHERITS
    for i in range(num_partitions):
        cursor.execute(f'''
            CREATE TABLE {partition_table_name}{i} ()
            INHERITS ({partition_table_name});
        ''')

    # 3. Initially distribute rows using ROW_NUMBER()
    for i in range(num_partitions):
        cursor.execute(f'''
            INSERT INTO {partition_table_name}{i} ({column_names})
            SELECT {column_names}
            FROM (
                SELECT *,
                       ROW_NUMBER() OVER () AS rn
                FROM {data_table_name}
            ) AS numbered_rows
            WHERE (rn - 1) % {num_partitions} = {i};
        ''')

    # 4. Create trigger function for future inserts
    trigger_function_name = f"{partition_table_name}_insert_trigger_function"

    count_statements = []
    selection_statements = []

    for i in range(num_partitions):
        count_statements.append(
            f"SELECT COUNT(*) INTO count_{i} "
            f"FROM ONLY {partition_table_name}{i};"
        )

    for i in range(1, num_partitions):
        selection_statements.append(
            f'''
            IF count_{i} < min_count THEN
                min_count := count_{i};
                target_partition := {i};
            END IF;
            '''
        )

    count_variables = "\n".join(
        f"count_{i} BIGINT;" for i in range(num_partitions)
    )

    count_sql = "\n".join(count_statements)
    selection_sql = "\n".join(selection_statements)

    insert_cases = []

    for i in range(num_partitions):
        values = ", ".join(
            f"NEW.{column}" for column in header_dict.keys()
        )

        insert_cases.append(f'''
            IF target_partition = {i} THEN
                INSERT INTO {partition_table_name}{i} ({column_names})
                VALUES ({values});
                RETURN NULL;
            END IF;
        ''')

    insert_case_sql = "\n".join(insert_cases)

    trigger_function_query = f'''
        CREATE OR REPLACE FUNCTION {trigger_function_name}()
        RETURNS TRIGGER AS $$
        DECLARE
            {count_variables}
            min_count BIGINT;
            target_partition INTEGER;
        BEGIN

            {count_sql}

            min_count := count_0;
            target_partition := 0;

            {selection_sql}

            {insert_case_sql}

            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
    '''

    cursor.execute(trigger_function_query)

    # 5. Create BEFORE INSERT trigger on parent
    trigger_name = f"{partition_table_name}_insert_trigger"

    cursor.execute(f'''
        CREATE TRIGGER {trigger_name}
        BEFORE INSERT ON {partition_table_name}
        FOR EACH ROW
        EXECUTE FUNCTION {trigger_function_name}();
    ''')

    connection.commit()
    cursor.close()




def delete_partitions(table_name, num_partitions, connection):
    """
    Delete the partition tables created for testing.
    This function is not graded.
    """

    cursor = connection.cursor()

    for i in range(num_partitions):
        cursor.execute(
            f"DROP TABLE IF EXISTS {table_name}{i} CASCADE;"
        )

    cursor.execute(
        f"DROP TABLE IF EXISTS {table_name} CASCADE;"
    )

    connection.commit()
    cursor.close()
