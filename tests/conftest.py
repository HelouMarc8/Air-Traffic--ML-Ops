"""Shared pytest fixtures.

Tests use small synthetic data and a local SparkSession only: no Kafka, OpenSky or MLflow server.
"""

import os
import sys

import pytest


@pytest.fixture(scope="session")
def spark():
    """A single-threaded local SparkSession shared by the whole test run."""
    pyspark_sql = pytest.importorskip("pyspark.sql")

    # Run Spark workers with the project's Python. Otherwise Spark looks up "python3" on PATH,
    # which on Windows is the Microsoft Store alias, and the worker never connects back.
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)

    session = (
        pyspark_sql.SparkSession.builder.master("local[1]")
        .appName("airspace-monitor-tests")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "1")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()
