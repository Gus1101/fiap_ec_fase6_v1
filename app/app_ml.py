# Other Settings
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Libs Import
from src.backend.database_layer.db_conn import DBClient
from src.backend.ml_layer.clusterization import HierarchicalClustering

# RDS Client and ML Set up
schema_name = "public"
table_name = "gold_mmr_contratacoes_12m"

destination_table_original = f"hierarchical_clusters_original"
destination_table_scaled = f"hierarchical_clusters_scaled"

postgres_client = DBClient()

hierarchical = HierarchicalClustering(table_name=table_name)

summary, metrics = hierarchical.run_pipeline(
    table_name_original=destination_table_original,
    table_name_scaled=destination_table_scaled,
    dendrogram_corte=80,    
    plot_pca=True,          
    auto_clusters=True,     
    min_clusters=2,
    max_clusters=10
)