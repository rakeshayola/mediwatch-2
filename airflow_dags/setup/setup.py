# Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Setup script for the 'airflow_common' package.

This script uses setuptools to package and install the 'common' Python package,
which is located in the parent directory relative to the 'airflow_dags/setup' directory.
It is intended to be executed from within the 'airflow_dags' directory.

Attributes:
    name (str): The name of the package to be installed ('airflow_common').
    version (str): The version of the package.
    packages (list): List of packages to include, found in the parent directory and matching 'common' or its submodules.
    package_dir (dict): Mapping indicating that packages are located in the parent directory.

Note:
    This setup script is specifically designed for the project structure where 'common' resides outside the current directory.
"""

from setuptools import setup, find_packages

setup(
    name="airflow_common",
    version="0.1",
    packages=find_packages(where="../", include=["common", "common.*"]),
    package_dir={"": "../"},
)
# This setup script is designed to be run from the airflow_dags directory.
# It will install the common package located in the parent directory.