from datetime import datetime, timedelta
from airflow import DAG
from airflow.models import BaseOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.decorators import apply_defaults


class TimeDiff(BaseOperator):
    """Muestra la diferencia entre diff_date y la fecha/hora actual."""

    @apply_defaults
    def __init__(self, diff_date: datetime, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.diff_date = diff_date

    def execute(self, context):
        diff = datetime.now() - self.diff_date
        self.log.info("Diferencia con la fecha actual: %s", diff)
        return str(diff)

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(1900, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(seconds=5),
}

with DAG(
    dag_id='test',
    default_args=default_args,
    schedule_interval='0 3 * * *', 
    catchup=False,
) as dag:

    start = DummyOperator(task_id='start')
    end   = DummyOperator(task_id='end')

    N = 6
    lista_tareas= [DummyOperator(task_id=f'task_{n}') for n in range(1, N + 1)]

    tareas_impares  = [t for n, t in enumerate(lista_tareas, start=1) if n % 2 != 0]
    tareas_pares = [t for n, t in enumerate(lista_tareas, start=1) if n % 2 == 0]

    for tareas_impares in tareas_impares:
        tareas_impares >> tareas_pares

    time_diff_task = TimeDiff(
        task_id='time_diff',
        diff_date=datetime(2025, 1, 1),
    )

    start >> tareas_impares
    tareas_pares >> time_diff_task >> end
