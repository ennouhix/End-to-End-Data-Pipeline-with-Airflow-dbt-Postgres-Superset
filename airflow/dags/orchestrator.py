from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from datetime import datetime, timedelta
from docker.types import Mount
import sys

sys.path.append('/opt/airflow/api-request')

# Import only the function, do not run it !
from insert_data import main as insert_main


default_args = {
    'owner': 'airflow',
    'start_date': datetime(2025, 1, 1),  # éviter les problèmes
    'catchup': False,
    'description': 'Orchestrator DAG for Weather API data pipeline',
}


with DAG(
    dag_id='Weather_api_dbt_orchestrator',
    default_args=default_args,
    schedule_interval=timedelta(minutes=1)
):

    task1 = PythonOperator(
        task_id='fetch_weather_data',
        python_callable=insert_main  # PAS d'appel, juste référence
    )

    task2 = DockerOperator(
        task_id='transform_data_task',
        image='ghcr.io/dbt-labs/dbt-postgres:1.9.latest',
        command='run',
        mounts=[
            Mount(source='/opt/airflow/dbt/my_project', target='/usr/app', type='bind'),
            Mount(source='/opt/airflow/dbt/profiles.yml', target='/root/.dbt/profiles.yml', type='bind'),
        ],
        working_dir='/usr/app',
        network_mode='w_data_my-network',
        docker_url='unix://var/run/docker.sock',
        auto_remove=True
    )

    task1 >> task2
