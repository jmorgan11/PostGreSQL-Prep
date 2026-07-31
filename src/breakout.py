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
        table = in_table_name + "_" + str(zone)
        schema = 'production'
        schema_table = schema + '.' + table
        utm_zone = 32600 + zone

        print(schema_table, utm_zone)

        print('\tclipping')
        cursor.execute(f"""
            SELECT production.breakout_utm('{in_table_name}_{str(zone)}', {zone});
        """)
        connection.commit()


if __name__ == '__main__':
    database = 'nfhl_data'
    date = sys.argv[1]
    table_name = f's_fld_haz_ar_{date}_utm'

    main(in_database=database,
         in_table_name=table_name)
