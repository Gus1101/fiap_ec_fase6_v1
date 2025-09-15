#Libs import
import pandas as pd

import sys
import psycopg2
import os
import glob
import re

from unidecode import unidecode
from psycopg2.extras import execute_values
from dotenv import load_dotenv

#Settings
load_dotenv(".env")

#Code
class DBClient:

    """
    Classe utilizada para conectar e performar operações no Postgres
    """

    def __init__(self):
        self._envs = {
            "host": os.environ.get("HOST"),
            "user": os.environ.get("USER"),
            "password": os.environ.get("PASSWORD"),
            "dbname": os.environ.get("DBNAME"),
            "port": os.environ.get("PORT"),
        }

        for var in self._envs:
            if self._envs[var] is None:
                print(f"Variável de ambiente {var} não configurada")
                sys.exit(1)

    def conectar(self):

        """
        Função utilizada para realizar a conexão com o banco de dados

        :return: Retorna a conexão com o banco de dados
        """
        try:
            conn = psycopg2.connect(
                host=self._envs["host"],
                user=self._envs["user"],
                password=self._envs["password"],
                dbname=self._envs["dbname"],
                port=self._envs["port"],
            )
        except Exception as e:
            print("Erro ao conectar ao banco de dados:", e)
            sys.exit(1)

        return conn

    def get_data(self, sql_string: str) -> pd.DataFrame:
        """
        Função utilizada para realizar queries no banco de dados.
        Aceita apenas DQL (ex: SELECT).
        """

        conn = self.conectar()

        allowed_starts = ("SELECT", "SHOW", "DESCRIBE", "EXPLAIN")

        if not sql_string.strip().upper().startswith(allowed_starts):
            raise ValueError("Apenas comandos DQL (ex: SELECT) são permitidos.")

        cursor = conn.cursor()
        cursor.execute(sql_string)

        # Resultado da query
        result = cursor.fetchall()

        # Extrai os nomes reais das colunas do banco
        colnames = [desc[0] for desc in cursor.description]

        cursor.close()
        conn.close()

        # Cria DataFrame com colunas nomeadas
        dataframe = pd.DataFrame(result, columns=colnames)

        return dataframe

    def put_data(self, dataframe: pd.DataFrame, table_name: str):

        """
        Insere um DataFrame em uma tabela PostgreSQL (cria se não existir).
        Usa tipos SQL mapeados e bulk insert (execute_values) para performance.
        """

        # Padroniza os nomes das colunas
        def normalize_col(col):
            col = unidecode(str(col)).strip().lower().replace(" ", "_")
            col = re.sub(r'[^a-z0-9_]', '_', col)
            col = re.sub(r'_+', '_', col)  
            col = col.strip('_')          
            return col

        dataframe.columns = [normalize_col(col) for col in dataframe.columns]

        conn = self.conectar()
        cursor = conn.cursor()

        def map_dtype(dtype):
            if pd.api.types.is_integer_dtype(dtype):
                return "INTEGER"
            elif pd.api.types.is_float_dtype(dtype):
                return "FLOAT"
            elif pd.api.types.is_bool_dtype(dtype):
                return "BOOLEAN"
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                return "TIMESTAMP"
            else:
                return "TEXT"

        create_columns = ', '.join([
            f'"{col}" {map_dtype(dtype)}'
            for col, dtype in dataframe.dtypes.items()
        ])

        create_query = f'DROP TABLE IF EXISTS "{table_name}" CASCADE; CREATE TABLE "{table_name}" ({create_columns});'

        dataframe = dataframe.where(pd.notnull(dataframe), None)
        columns = ', '.join([f'"{col}"' for col in dataframe.columns])
        values = dataframe.values.tolist()

        insert_query = f'INSERT INTO "{table_name}" ({columns}) VALUES %s'

        try:
            cursor.execute(create_query)
            execute_values(cursor, insert_query, values, page_size=10000)
            conn.commit()
            print(f"{len(values)} linhas inseridas na tabela '{table_name}'.")
        except Exception as e:
            conn.rollback()
            raise e
        
        finally:
            cursor.close()
            conn.close()

    def load_csvs_to_rds(self, data_path: str):
            
            """
            Carrega todos os arquivos CSV de um diretório e insere no banco RDS.

            :param data_path: Caminho para o diretório dos arquivos CSV.
            """

            csv_files = glob.glob(os.path.join(data_path, "*.csv"))
            dfs = {}

            for path in csv_files:

                try:
                    df = pd.read_csv(path, sep=";", decimal=".", encoding="utf-8-sig")

                except UnicodeDecodeError:
                    df = pd.read_csv(path, sep=";", decimal=".", encoding="latin1")

                name = os.path.splitext(os.path.basename(path))[0]
                dfs[name] = df

            for name, df in dfs.items():
                print(f"--- Início carga {name} ---")
                self.put_data(dataframe=df, table_name=name)
                print(f"--- Fim carga {name} ---")