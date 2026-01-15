# setup.py - Instalador del sistema
from setuptools import setup, find_packages

setup(
    name="red_rescate",
    version="1.0.0",
    description="Sistema de Red de Rescate de Ciervo de los Pantanos",
    author="Equipo de Conservación",
    packages=find_packages(),
    install_requires=[
        'fastapi>=0.104.0',
        'uvicorn>=0.24.0',
        'pydantic>=2.0.0',
    ],
    entry_points={
        'console_scripts': [
            'rescate-main=main:main',
            'rescate-ciudadano=app-ciudadana:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Science/Research',
        'Topic :: Scientific/Engineering :: Bio-Informatics',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3.8',
    ],
    python_requires='>=3.8',
)