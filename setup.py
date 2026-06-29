from setuptools import setup, find_packages

setup(
    name="markdown_parser",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "markdown",
        "python-docx",
        "beautifulsoup4",
        "pygments",
    ],
    author="M. Kalyan Sai Prasad",
    description="A professional AI-focused Markdown to HTML/Docx/JSON converter",
)
