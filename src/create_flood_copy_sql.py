"""Creates a SQL query to copy the s_fld_haz_ar table in the Postgresql instance."""
import os

# Previous date
previous_date = "20260501"

# Current date of the zip file
service_version = "20260601"

# Path to the zip files
zip_file_path = r"/mnt/mapvol/layers/zips" + service_version

# CIDs of the zip files in the zip_file_path
cid_list = [zip_file[0:6] for zip_file in os.listdir(zip_file_path)]

# Build up the CID string for the query
cid_string = ""
for cid in cid_list:
    cid_string += "'" 
    cid_string += cid
    cid_string += "'," 
cid_string = cid_string[0:-1]  # Remove the last comma

# Create the SQL query
sql_query = f"""SELECT * 
                INTO production.s_fld_haz_ar_{service_version} 
                FROM production.s_fld_haz_ar_{previous_date}
                WHERE "DFIRM_ID" NOT IN ({cid_string});"""

print(sql_query)
