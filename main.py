#!/usr/bin/env python3
"""Script principal que descarga datos de Chess.com y los sube a BigQuery."""

import os
import argparse
from api_downloader import ChessApiDownloader
from bigquery_uploader import BigQueryUploader


def main() -> None:

    # Configuramos argumentos con argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", required=True, default="hikaru")
    parser.add_argument("--year", type=int, required=True, default=2024)
    parser.add_argument("--month", type=int, required=True, default=1)
    parser.add_argument("--project", required=True, default = "big-data-guille")
    parser.add_argument("--dataset", required=True, default = "SANDBOX_CHESS_DATA")
    parser.add_argument("--credentials", required=True,default=os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"))
    parser.add_argument("--max-records", type=int, default=200)
    args = parser.parse_args()

    # Validar que username sea válido
    if not args.username or len(args.username.strip()) == 0:
        print("Error: username no puede estar vacío")
        return

    # Validar que month esté entre 1 y 12
    if args.month < 1 or args.month > 12:
        print(f"Error: month debe estar entre 1 y 12 (recibido: {args.month})")
        return

    # Inicializar ChessApiDownloader
    downloader = ChessApiDownloader(
        base_url="https://api.chess.com/pub",
        headers={"User-Agent": "api-to-bq/1.0"},
    )

    print(f"Descargando partidas de {args.username} ({args.year}/{args.month:02d})...")
    df_games = downloader.get_games_month_df(args.username, args.year, args.month, max_records=args.max_records)

    if df_games is None or df_games.empty:
        print("No se descargaron partidas.")
        return

    print(f"Descargadas {len(df_games)} partidas")

    # Inicializar BigQueryUploader
    uploader = BigQueryUploader(
        project=args.project,
        dataset=args.dataset,
        credentials_path=args.credentials,
    )

    # Subir el DataFrame a BigQuery
    uploader.upload_dataframe(df_games, table_name="chess_games", write_disposition="WRITE_TRUNCATE")

    print("Proceso completado")


if __name__ == "__main__":
    main()
