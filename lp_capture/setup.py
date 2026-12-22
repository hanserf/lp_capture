from setuptools import setup, find_packages

setup(
    name="lp_capture",
    version="0.1.0",
    author="User",
    description="A tool for indexing and cleaning LP recordings",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "librosa",
        "pydub",
        "scipy",
        "numpy",
        "plotly",
        "mutagen",
        "sqlalchemy",
        "scikit-learn",
        "sentence-transformers",
        "ffmpeg-python",
        "soundfile",
        "streamlit",
        "pychromaprint",
        "fastapi",
        "uvicorn",
    ],
    python_requires=">=3.8",
    include_package_data=True,
    entry_points={
        'console_scripts': [
            'lp_capture = lp_capture.cli:main',
        ],
    },
)
