# Settings up RDS Client and loads CSV files into the RDS database.

# Other Settings
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Lib Imports
from src.backend.database_layer.db_conn import DBClient

# RDS Client
rds_client = DBClient()
rds_client.load_csvs_to_rds(data_path="C:/Users/augus/OneDrive/desktop/estudos/faculdade/fase6/fiap_ec_fase6_v1/data")