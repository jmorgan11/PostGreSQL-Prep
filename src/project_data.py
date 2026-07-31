import psycopg2
import sys


def main(in_database, in_table_name):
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
        schema = 'production'
        schema_table = schema + '.' + table
        utm_zone = 32600 + zone

        print(schema_table, utm_zone)

        print('\tadding column')
        cursor.execute(f"""
            ALTER TABLE {schema_table}
            ADD COLUMN geom_utm geometry;
        """)

        print('\tsetting coordinates')
        cursor.execute(f"""
            UPDATE {schema_table}
            SET geom_utm = ST_Transform(ST_Force2d(geom), {utm_zone});
        """)

        print('\tupdating SRID')
        cursor.execute(f"""
            SELECT UpdateGeometrySRID('{schema}', '{table}', 'geom_utm', {utm_zone});
        """)

        connection.commit()
        print('\tdone\n')


if __name__ == '__main__':
    date = sys.argv[1]
    database = 'nfhl_data'
    table_name = 's_fld_haz_ar_' + date + '_utm_'

    main(in_database=database, in_table_name=table_name)
