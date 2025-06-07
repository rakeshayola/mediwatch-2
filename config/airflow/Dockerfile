FROM apache/airflow:2.10.5

# Switch to root to copy files
USER root
# Copy the common package
COPY airflow_dags/common /opt/airflow/common/
COPY airflow_dags/setup /opt/airflow/setup/
# Change ownership so airflow user can install and access
RUN chown -R airflow: /opt/airflow/common /opt/airflow/setup
# Switch back to airflow user before installing
USER airflow
# Install the package as airflow user (editable, no build isolation)
RUN pip install --no-cache-dir --no-build-isolation --editable /opt/airflow/setup


# Install the requirements for the Airflow DAGs
COPY config/airflow/requirements.txt /
RUN pip install --upgrade --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" -r /requirements.txt

