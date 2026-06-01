CREATE OR REPLACE TABLE `big-data-guille.INTEGRATION.integration_prueba_tecnica`
AS (

  WITH data_hikaru AS (
    SELECT
      uuid,
      url,
      time_control,
      CAST(SPLIT(time_control, '+')[SAFE_OFFSET(0)] AS INT64)                  AS base_time_seconds,
      COALESCE(CAST(SPLIT(time_control, '+')[SAFE_OFFSET(1)] AS INT64), 0)     AS increment_seconds,
      accuracies.black,
      accuracies.white,
      time_class,
      rated,
      white_username,
      white_rating,
      white_result,
      black_result,
      black_rating,
      black_username,
      CASE WHEN black_username = 'Hikaru' AND black_result = 'win'
           THEN 1 ELSE 0 END AS hikaru_black_wins,
      CASE WHEN white_username = 'Hikaru' AND white_result = 'win'
           THEN 1 ELSE 0 END AS hikaru_white_wins,
      CASE WHEN black_username = 'Hikaru' AND black_result IN ('50move','insufficient','repetition','timevsinsufficient')
           THEN 1 ELSE 0 END AS hikaru_black_draws,
      CASE WHEN white_username = 'Hikaru' AND white_result IN ('50move','insufficient','repetition','timevsinsufficient')
           THEN 1 ELSE 0 END AS hikaru_white_draws,
      CASE WHEN white_username = 'Hikaru' AND white_result IN ('checkmated','resigned','timeout')
           THEN 1 ELSE 0 END AS hikaru_white_loss,
      CASE WHEN black_username = 'Hikaru' AND black_result IN ('checkmated','resigned','timeout')
           THEN 1 ELSE 0 END AS hikaru_black_loss,
      CASE WHEN white_username = 'Hikaru' THEN 'white' ELSE 'black' END AS hikaru_color,
      CURRENT_DATE AS execution_date
    FROM `big-data-guille.SANDBOX_CHESS_DATA.chess_games`
  )

  SELECT
    dh.*,
    CASE
      WHEN (white_username = 'Hikaru' AND white_result = 'win')
        OR (black_username = 'Hikaru' AND black_result = 'win') THEN 'win'
      WHEN (white_username = 'Hikaru' AND white_result IN ('50move','insufficient','repetition','timevsinsufficient','stalemate','agreed','threerepetition'))
        OR (black_username = 'Hikaru' AND black_result IN ('50move','insufficient','repetition','timevsinsufficient','stalemate','agreed','threerepetition')) THEN 'draw'
      ELSE 'loss'
    END AS hikaru_result
  FROM data_hikaru AS dh
  QUALIFY ROW_NUMBER() OVER (PARTITION BY uuid ORDER BY uuid) = 1

)
