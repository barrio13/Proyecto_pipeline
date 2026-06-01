#!/usr/bin/env python3
"""Módulo con BigQueryUploader para subir datos a BigQuery."""

from typing import Optional, List

import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account


class BigQueryUploader:
    """Sube DataFrames a tablas de BigQuery."""

    def __init__(self,project: str,dataset: str,client: Optional[bigquery.Client] = None,credentials_path: Optional[str] = None,):
        self.project = project
        self.dataset = dataset
        self.credentials_path = credentials_path

        if client is not None:
            self.client = client
        elif credentials_path is not None:
            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            self.client = bigquery.Client(project=project, credentials=credentials)
        else:
            self.client = bigquery.Client(project=project)

    def upload_dataframe(self,df: pd.DataFrame,table_name: str,write_disposition: str = "WRITE_TRUNCATE",) -> None:
        """Carga un DataFrame a una tabla de BigQuery.

        Parámetros:
        - df: DataFrame a cargar
        - table_name: nombre de la tabla en BigQuery
        - write_disposition: 'WRITE_TRUNCATE' o 'WRITE_APPEND'
        """
        table_id = f"{self.project}.{self.dataset}.{table_name}"
        job_config = bigquery.LoadJobConfig(write_disposition=write_disposition)
        
        job = self.client.load_table_from_dataframe(df, table_id, job_config=job_config)
        job.result()
        
        print(f"Subidos {len(df)} registros a {table_id}")

    def create_table(self, table_name: str, schema: Optional[List[bigquery.SchemaField]] = None) -> None:
        """Crea una tabla en BigQuery.

        Parámetros:
        - table_name: nombre de la tabla
        - schema: lista de google.cloud.bigquery.SchemaField
        """
        table_id = f"{self.project}.{self.dataset}.{table_name}"
        
        if schema:
            table = bigquery.Table(table_id, schema=schema)
        else:
            table = bigquery.Table(table_id)
        
        table = self.client.create_table(table)
        print(f"Tabla creada: {table.project}.{table.dataset_id}.{table.table_id}")

    def delete_table(self, table_name: str, not_found_ok: bool = True) -> None:
        """Elimina una tabla de BigQuery.

        Parámetros:
        - table_name: nombre de la tabla a eliminar
        - not_found_ok: si True, no lanza error si la tabla no existe
        """
        table_id = f"{self.project}.{self.dataset}.{table_name}"
        self.client.delete_table(table_id, not_found_ok=not_found_ok)
        print(f"Tabla eliminada: {table_id}")
