from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

default_args = {
    'owner': 'airflow',
}

with DAG(
    dag_id='hello_airflow',
    description='A simple Hello World DAG',
    schedule_interval=None,  # Run manually
    start_date=datetime(2025,2, 1),
    catchup=False,
    default_args=default_args,
    tags=['example']
) as dag:

    hello_task = BashOperator(
        task_id='say_hello',
        bash_command='echo "Hello from Airflow!"'
    )

    hello_task
