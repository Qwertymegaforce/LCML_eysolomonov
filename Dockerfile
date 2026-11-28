FROM apache/airflow:3.4.0-python3.12

USER root

RUN apt-get update && \
    apt-get install -y git && \
    apt-get clean


COPY pipeline/ /opt/airflow/pipeline/

USER airflow

RUN pip install --no-cache-dir apache-airflow-providers-docker