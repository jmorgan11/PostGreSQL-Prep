import psycopg2
import sys


def main(in_database, in_table_name, in_source_table_name):
    connection = psycopg2.connect(
        host='10.120.0.5',
        port=5432,
        database=in_database,
        user='postgres',
        password='Atkins#PG1')

    cursor = connection.cursor()

    zones = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11,
             12, 13, 14, 15, 16, 17, 18, 19, 20,
             55, 59, 60)

    for zone in zones:
        table = in_table_name + str(zone)
        source_table = in_source_table_name + str(zone)
        view = f"{table}_view"
        index = view + '_index'
        schema = 'production'
        schema_table = schema + '.' + source_table
        schema_view = schema + '.' + view

        print(schema_table)

        print('\tcreating view')
        cursor.execute(f"""
            CREATE MATERIALIZED VIEW {schema_view}
            AS
            (SELECT * FROM {schema_table} WHERE LOWER("ZONE_SUBTY") = 'floodway') WITH DATA;
        """)

        print('\tadding index')
        cursor.execute(f"""
            CREATE INDEX {index}
            ON {schema_view}
            USING GIST (geom_utm);
        """)

        print('\tgranting permissions')
        cursor.execute(f"""
            GRANT SELECT ON {schema_view}
            TO db_viewer;
        """)

        connection.commit()
        print('\tdone\n')


if __name__ == '__main__':
    date = sys.argv[1]  # Format should be year month day. Example: 20250101
    database = 'nfhl_data'
    table_name = 'floodway_' + date + '_utm_'
    source_table = 's_fld_haz_ar_' + date + '_utm_'

    main(in_database=database,
         in_table_name=table_name,
         in_source_table_name=source_table)
