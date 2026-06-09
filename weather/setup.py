from setuptools import setup, find_packages

setup(
    name="skin-weather",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pydantic>=2.0.0",
        "numpy>=1.24.0",
    ],
)
