"""Load data from the FEMA MSC shapefiles, in zip format, to a PostgreSQL instance"""
import psycopg2
import os
import sys
import shutil
from osgeo import ogr
import zipfile

error_list = []


def connect_to_database():
    """Create a connection to the PostgreSQL database."""
    try:
        conn = psycopg2.connect(host="10.120.0.5",
                                database="nfhl_data",
                                user="postgres",
                                password="Atkins#PG1")
        return conn
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"ERROR: {error}")


def load_s_pol_ar_shapefile(db_conn, zip_file_name, service_version):
    """Load an S_POL_AR shapefile into the database.  This appends the data.  It does NOT overwrite
       any existing data."""
    cursor = db_conn.cursor()
    print(f"\t...loading data for S_POL_AR")
    try:
        fName = "S_POL_AR.shp"
        shapefile = ogr.Open(fName)
        layer = shapefile.GetLayer(0)

        # Dictionary of fields that should exist in the S_FLD_HAZ_AR shapefile
        fields_dict = {"DFIRM_ID": "",
                       "VERSION_ID": "",
                       "POL_AR_ID": "",
                       "POL_NAME1": "",
                       "POL_NAME2": "",
                       "POL_NAME3": "",
                       "CO_FIPS": "",
                       "ST_FIPS": "",
                       "COMM_NO": "",
                       "CID": "",
                       "ANI_TF": "",
                       "ANI_FIRM": "",
                       "COM_NFO_ID": "",
                       "SOURCE_CIT": ""}

        feature_count = 0
        # Iterate through each feature in the shapefile.
        for i in range(layer.GetFeatureCount()):
            feature_count += 1
            feature = layer.GetFeature(i)

            # Get the geometry of the current feature.
            geometry = feature.GetGeometryRef()

            # Populate the values in the dictionary with the current feature's values.
            for key in fields_dict.keys():
                fields_dict[key] = feature.GetField(key)

            for key, value in fields_dict.items():
                if not value:
                    fields_dict[key] = ''


            # Insert the row into the table.

            cursor.execute(f"""INSERT INTO production.s_pol_ar_{service_version} ("DFIRM_ID",
                                                                                  "VERSION_ID",
                                                                                  "POL_AR_ID",
                                                                                  "POL_NAME1",
                                                                                  "POL_NAME2",
                                                                                  "POL_NAME3",
                                                                                  "CO_FIPS",
                                                                                  "ST_FIPS",
                                                                                  "COMM_NO",
                                                                                  "CID",
                                                                                  "ANI_TF",
                                                                                  "ANI_FIRM",
                                                                                  "COM_NFO_ID",
                                                                                  "SOURCE_CIT",
                                                                                  geom)
                               VALUES ('{fields_dict["DFIRM_ID"]}',
                                       '{fields_dict["VERSION_ID"]}',
                                       '{fields_dict["POL_AR_ID"]}',
                                       '{fields_dict["POL_NAME1"]}',
                                       '{fields_dict["POL_NAME2"]}',
                                       '{fields_dict["POL_NAME3"]}',
                                       '{fields_dict["CO_FIPS"]}',
                                       '{fields_dict["ST_FIPS"]}',
                                       '{fields_dict["COMM_NO"]}',
                                       '{fields_dict["CID"]}',
                                       '{fields_dict["ANI_TF"]}',
                                       '{fields_dict["ANI_FIRM"]}',
                                       '{fields_dict["COM_NFO_ID"]}',
                                       '{fields_dict["SOURCE_CIT"]}',
                                       ST_Multi('{geometry}'))""")

        # Commit to the database.
        db_conn.commit()

        print(f"\t...loaded {feature_count}")
        return feature_count
    except:
        print("\t...error...")
        db_conn.commit()
        error_list.append(zip_file_name)
        return 0


def load_s_fld_haz_ar_shapefile(db_conn, zip_file_name, service_version):
    """Load an S_FLD_HAZ_AR shapefile into the database.  This appends the data.  It does NOT overwrite
       any existing data."""
    cursor = db_conn.cursor()
    print(f"\t...loading data for S_FLD_HAZ_AR")
    try:
        fName = "S_FLD_HAZ_AR.shp"
        shapefile = ogr.Open(fName)
        layer = shapefile.GetLayer(0)

        # Dictionary of fields that should exist in the S_FLD_HAZ_AR shapefile
        fields_dict = {"DFIRM_ID": "",
                       "VERSION_ID": "",
                       "FLD_AR_ID": "",
                       "STUDY_TYP": "",
                       "FLD_ZONE": "",
                       "ZONE_SUBTY": "",
                       "SFHA_TF": "",
                       "STATIC_BFE": -9999,
                       "V_DATUM": "",
                       "DEPTH": -9999,
                       "LEN_UNIT": "",
                       "VELOCITY": -9999,
                       "VEL_UNIT": "",
                       "AR_REVERT": "",
                       "AR_SUBTRV": "",
                       "BFE_REVERT": -9999,
                       "DEP_REVERT": -9999,
                       "DUAL_ZONE": "",
                       "SOURCE_CIT": ""}

        feature_count = 0

        # Iterate through each feature in the shapefile.
        for i in range(layer.GetFeatureCount()):
            feature_count += 1
            feature = layer.GetFeature(i)

            # Get the geometry of the current feature.
            geometry = feature.GetGeometryRef()

            # Populate the values in the dictionary with the current feature's values.
            for key in fields_dict.keys():
                fields_dict[key] = feature.GetField(key)

            # Check for incorrectly attributed data.
            if not fields_dict["DUAL_ZONE"]:
                fields_dict["DUAL_ZONE"] = ""
            if not fields_dict["STATIC_BFE"]:
                fields_dict["STATIC_BFE"] = -9999
            if not fields_dict["DEPTH"]:
                fields_dict["DEPTH"] = -9999
            if not fields_dict["VELOCITY"]:
                fields_dict["VELOCITY"] = -9999
            if not fields_dict["BFE_REVERT"]:
                fields_dict["BFE_REVERT"] = -9999
            if not fields_dict["DEP_REVERT"]:
                fields_dict["DEP_REVERT"] = -9999

            for key, value in fields_dict.items():
                if not value:
                    fields_dict[key] = ''

            # Insert the row into the table.
            cursor.execute(f"""INSERT INTO production.s_fld_haz_ar_{service_version} ("DFIRM_ID",
                                                                                      "VERSION_ID",
                                                                                      "FLD_AR_ID",
                                                                                      "STUDY_TYP",
                                                                                      "FLD_ZONE",
                                                                                      "ZONE_SUBTY",
                                                                                      "SFHA_TF",
                                                                                      "STATIC_BFE",
                                                                                      "V_DATUM",
                                                                                      "DEPTH",
                                                                                      "LEN_UNIT",
                                                                                      "VELOCITY",
                                                                                      "VEL_UNIT",
                                                                                      "AR_REVERT",
                                                                                      "AR_SUBTRV",
                                                                                      "BFE_REVERT",
                                                                                      "DEP_REVERT",
                                                                                      "DUAL_ZONE",
                                                                                      "SOURCE_CIT",
                                                                                      geom)
                               VALUES ('{fields_dict["DFIRM_ID"]}',
                                       '{fields_dict["VERSION_ID"]}',
                                       '{fields_dict["FLD_AR_ID"]}',
                                       '{fields_dict["STUDY_TYP"]}',
                                       '{fields_dict["FLD_ZONE"]}',
                                       '{fields_dict["ZONE_SUBTY"]}',
                                       '{fields_dict["SFHA_TF"]}',
                                       '{fields_dict["STATIC_BFE"]}',
                                       '{fields_dict["V_DATUM"]}',
                                       '{fields_dict["DEPTH"]}',
                                       '{fields_dict["LEN_UNIT"]}',
                                       '{fields_dict["VELOCITY"]}',
                                       '{fields_dict["VEL_UNIT"]}',
                                       '{fields_dict["AR_REVERT"]}',
                                       '{fields_dict["AR_SUBTRV"]}',
                                       '{fields_dict["BFE_REVERT"]}',
                                       '{fields_dict["DEP_REVERT"]}',
                                       '{fields_dict["DUAL_ZONE"]}',
                                       '{fields_dict["SOURCE_CIT"]}',
                                       ST_Multi(ST_GeomFromText('{geometry}')))""")

        # Commit to the database.
        db_conn.commit()

        print(f"\t...loaded {feature_count}")
        return feature_count

    except:
        print("\t...error...")
        db_conn.commit()
        error_list.append(zip_file_name)
        return 0


def extract_from_zipfile(zip_file_path, file_name="S_FLD_HAZ_AR"):
    """Extract the files out of zip file that begin with the file_name value."""

    print(f"\t...extracting zip files for {file_name}")

    # Zip file handler
    zip_handler = zipfile.ZipFile(zip_file_path)

    # List of file names to extract.
    file_names = []

    # Iterate through the zip file
    for zip_name in zip_handler.namelist():
        if zip_name.startswith(file_name):
            file_names.append(zip_name)

    # Iterate through the list of filenames to extract.
    for file_name in file_names:
        # Extract a specific file from the zip container
        f = zip_handler.open(file_name)

        # Save the extracted file
        content = f.read()

        # Write to the file.
        f = open(file_name, 'wb')
        f.write(content)

        # Close it.
        f.close()


def create_list_of_zip_files(folder):
    """Create a list of all zip files in a directory.  Each entry will include the folder path."""
    print("Getting zip list")
    zip_list = [os.path.join(folder, zip_file) for zip_file in os.listdir(folder) if zip_file.endswith(".zip")]

    return zip_list


def change_geom_field_type(db_conn, service_version, table_name='s_fld_haz_ar'):
    cursor = db_conn.cursor()

    print("Altering table geometry")

    cursor.execute(f"""ALTER TABLE production.{table_name}_{service_version}
                       ALTER COLUMN geom 
                       TYPE geometry(MultiPolygon, 4269)""")

    # Commit
    db_conn.commit()


def main(service_version):
    counter = 0

    # Feature class to load.  Update as need be.
    feature_classes_to_load = ['S_FLD_HAZ_AR']

    # Connect to the database
    db_connection = connect_to_database()

    # Get a list of zip files and their paths in a folder.
    zip_files = create_list_of_zip_files(f"/mnt/mapvol/layers/zips{service_version}")

    # Iterate through the zip_files.
    for index, zip_file in enumerate(zip_files):
        print(f"\n{index + 1} of {len(zip_files)}: {os.path.basename(zip_file)}")
      
        # Load the file into the database
        if 'S_POL_AR' in feature_classes_to_load:
            print("\tloading S_POL_AR")
            extract_from_zipfile(zip_file, file_name='S_POL_AR')
            counter += load_s_pol_ar_shapefile(db_connection, os.path.basename(zip_file), service_version)
        if 'S_FLD_HAZ_AR' in feature_classes_to_load:
            print("\tloading S_FLD_HAZ_AR")
            extract_from_zipfile(zip_file, file_name='S_FLD_HAZ_AR')
            counter += load_s_fld_haz_ar_shapefile(db_connection, os.path.basename(zip_file), service_version)                

    # Reset the geometry field
    print("\n")
    for feature_class in feature_classes_to_load:
        print(f"Reset geometry field for {feature_class}")
        change_geom_field_type(db_connection, service_version, table_name=feature_class.lower())

    print(f"\nTotal features loaded: {counter}")

    print("Errors found: ")
    for error in error_list:
        print(error)


if __name__ == "__main__":
    date = sys.argv[1]
    main(service_version=date)
