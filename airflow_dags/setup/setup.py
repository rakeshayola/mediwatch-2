from setuptools import setup, find_packages

setup(
    name="airflow_common",
    version="0.1",
    packages=find_packages(where="../", include=["common", "common.*"]),
    package_dir={"": "../"},
)
# This setup script is designed to be run from the airflow_dags directory.
# It will install the common package located in the parent directory.