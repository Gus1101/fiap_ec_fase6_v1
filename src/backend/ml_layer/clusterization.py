# Lib Imports
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
from sklearn.decomposition import PCA
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
import matplotlib.pyplot as plt
from src.backend.database_layer.db_conn import DBClient


class HierarchicalClustering:
    def __init__(self, table_name, n_clusters=5):
        self.schema_name = "public"
        self.table_name = table_name
        self.n_clusters = n_clusters
        self.scaler = StandardScaler()
        self.db_client = DBClient()

        self.data = None
        self.scaled_data = None
        self.linkage_matrix = None
        self.df_clusters_original = None
        self.df_clusters_scaled = None
        self.numeric_columns = None

    def load_data(self):
        query = f"SELECT * FROM {self.schema_name}.{self.table_name}"
        self.data = self.db_client.get_data(query)
        return self.data

    def scale_data(self):
        if self.data is None:
            raise ValueError("Nenhum dado carregado. Execute load_data() primeiro.")
        self.numeric_columns = self.data.select_dtypes(include=["int64", "float64"]).columns
        numeric_data = self.data[self.numeric_columns].fillna(self.data[self.numeric_columns].mean())
        self.scaled_data = self.scaler.fit_transform(numeric_data)
        return self.scaled_data

    def compute_linkage(self, method="ward", metric="euclidean"):
        if self.scaled_data is None:
            raise ValueError("Dados não escalados. Execute scale_data() primeiro.")
        self.linkage_matrix = linkage(self.scaled_data, method=method, metric=metric)
        return self.linkage_matrix

    def plot_dendrogram(self, figsize=(10, 5), truncate_mode="lastp", p=20, corte=None):
        if self.linkage_matrix is None:
            raise ValueError("Matriz de linkage não calculada. Execute compute_linkage() primeiro.")
        plt.figure(figsize=figsize)
        dendrogram(self.linkage_matrix, truncate_mode=truncate_mode, p=p, leaf_rotation=90.0, leaf_font_size=10.0)
        if corte is not None:
            plt.axhline(y=corte, c="red", lw=2, linestyle="--", label=f"Ponto de corte = {corte}")
            n_clusters_corte = len(set(fcluster(self.linkage_matrix, t=corte, criterion="distance")))
            plt.title(f"Dendrograma Hierárquico (Truncado) - {n_clusters_corte} clusters estimados")
            plt.legend()
        else:
            plt.title("Dendrograma Hierárquico (Truncado)")
        plt.xlabel("Clusters")
        plt.ylabel("Distância")
        plt.show()

    def assign_clusters(self, criterion="maxclust"):
        if self.linkage_matrix is None:
            raise ValueError("Matriz de linkage não calculada. Execute compute_linkage() primeiro.")
        clusters = fcluster(self.linkage_matrix, t=self.n_clusters, criterion=criterion)
        self.df_clusters_original = self.data.copy()
        self.df_clusters_original["Cluster"] = clusters
        self.df_clusters_scaled = self.data.copy()
        self.df_clusters_scaled[self.numeric_columns] = self.scaled_data
        self.df_clusters_scaled["Cluster"] = clusters
        return self.df_clusters_original, self.df_clusters_scaled

    def cluster_summary(self, use_scaled=False):
        df = self.df_clusters_scaled if use_scaled else self.df_clusters_original
        if df is None:
            raise ValueError("Clusters não atribuídos. Execute assign_clusters() primeiro.")
        counts = df.groupby("Cluster").size().rename("Count")
        means = df.groupby("Cluster")[self.numeric_columns].mean()
        summary = pd.concat([counts, means], axis=1)
        return summary

    def evaluate_clusters(self):
        if self.df_clusters_scaled is None:
            raise ValueError("Clusters não atribuídos. Execute assign_clusters() primeiro.")
        labels = self.df_clusters_scaled["Cluster"]
        X = self.df_clusters_scaled[self.numeric_columns]
        silhouette = silhouette_score(X, labels)
        davies_bouldin = davies_bouldin_score(X, labels)
        calinski = calinski_harabasz_score(X, labels)
        return {"Silhouette Score": silhouette, "Davies-Bouldin Index": davies_bouldin, "Calinski-Harabasz Score": calinski}

    def plot_clusters_pca(self, use_scaled=True):
        df = self.df_clusters_scaled if use_scaled else self.df_clusters_original
        if df is None:
            raise ValueError("Clusters não atribuídos. Execute assign_clusters() primeiro.")
        X = df[self.numeric_columns]
        labels = df["Cluster"]
        pca = PCA(n_components=2)
        reduced = pca.fit_transform(X)
        plt.figure(figsize=(8, 6))
        plt.scatter(reduced[:, 0], reduced[:, 1], c=labels, cmap="tab10", alpha=0.7)
        plt.title("Clusters visualizados em 2D (PCA)")
        plt.xlabel("Componente 1")
        plt.ylabel("Componente 2")
        plt.colorbar(label="Cluster")
        plt.show()

    def save_results(self, table_name_original, table_name_scaled):
        if self.df_clusters_original is None or self.df_clusters_scaled is None:
            raise ValueError("Clusters não atribuídos. Execute assign_clusters() primeiro.")
        self.db_client.put_data(dataframe=self.df_clusters_original, table_name=table_name_original)
        self.db_client.put_data(dataframe=self.df_clusters_scaled, table_name=table_name_scaled)

    # 🔹 Novo método: detecta automaticamente número ótimo de clusters
    def find_optimal_clusters(self, min_clusters=2, max_clusters=10):
        if self.linkage_matrix is None:
            raise ValueError("Matriz de linkage não calculada. Execute compute_linkage() primeiro.")
        scores = {}
        for k in range(min_clusters, max_clusters + 1):
            clusters = fcluster(self.linkage_matrix, t=k, criterion="maxclust")
            score = silhouette_score(self.scaled_data, clusters)
            scores[k] = score
        n_clusters_ideal = max(scores, key=scores.get)
        print(f"✅ Número ótimo de clusters: {n_clusters_ideal} (Silhouette Score = {scores[n_clusters_ideal]:.4f})")
        return n_clusters_ideal, scores
    
    def save_pca_results(self, table_name, use_scaled=True):
        df = self.df_clusters_scaled if use_scaled else self.df_clusters_original

        if df is None or df.empty:
            raise ValueError("DataFrame de clusters está vazio. Execute assign_clusters() primeiro.")

        if "Cluster" not in df.columns:
            # Força a atribuição se possível
            if self.df_clusters_original is not None and self.df_clusters_scaled is not None:
                print("⚠️ Coluna 'Cluster' não encontrada. Reatribuindo clusters...")
                self.assign_clusters()
                df = self.df_clusters_scaled if use_scaled else self.df_clusters_original
            else:
                raise ValueError("Coluna 'Cluster' não encontrada. Execute assign_clusters() antes de salvar PCA.")

        X = df[self.numeric_columns]
        labels = df["Cluster"]

        pca = PCA(n_components=2)
        reduced = pca.fit_transform(X)

        df_pca = pd.DataFrame({
            "componente_1": reduced[:, 0],
            "componente_2": reduced[:, 1],
            "Cluster": labels
        })

        self.db_client.put_data(dataframe=df_pca, table_name=table_name)
        print(f"🔹 Dados do PCA salvos na tabela '{table_name}'")

    def run_pipeline(
        self,
        table_name_original,
        table_name_scaled,
        table_name_pca="pca_results",
        dendrogram_corte=None,
        plot_pca=True,
        auto_clusters=False,
        min_clusters=2,
        max_clusters=10
    ):
        print("Carregando dados...")
        self.load_data()

        print(" Escalando dados...")
        self.scale_data()

        print("Calculando linkage matrix...")
        self.compute_linkage()

        if auto_clusters:
            print("Detectando número ótimo de clusters...")
            n_clusters_ideal, _ = self.find_optimal_clusters(min_clusters=min_clusters, max_clusters=max_clusters)
            self.n_clusters = n_clusters_ideal

        print("Plotando dendrograma...")
        self.plot_dendrogram(corte=dendrogram_corte)

        print("Atribuindo clusters...")
        self.assign_clusters()

        print("Resumo estatístico dos clusters:")
        summary = self.cluster_summary()
        print(summary)

        print("Avaliando clusters...")
        metrics = self.evaluate_clusters()
        print(metrics)

        if plot_pca:
            print("Visualizando clusters em 2D (PCA)...")
            self.plot_clusters_pca()

        print("Salvando resultados no banco...")
        self.save_results(table_name_original, table_name_scaled)

        if table_name_pca is not None:
            self.save_pca_results(table_name_pca)

        print("✅ Pipeline concluído!")
        return summary, metrics
