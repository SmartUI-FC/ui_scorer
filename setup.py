from setuptools import find_packages, setup

setup(
    name="ui_scorer",
    version="0.2.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    description="Score the UI of a website screenshot",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    python_requires=">=3.9",
    author="@SmartUI-FC GitHub organization",
    url="https://github.com/SmartUI-FC/ui_scorer",
    license="MIT License",
    install_requires=[
        "inference",
    ],
)
