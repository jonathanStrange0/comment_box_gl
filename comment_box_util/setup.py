from setuptools import setup, find_packages

VERSION = "0.0.4"
DESCRIPTION = "Comment Box Utility Functions"
LONG_DESCRIPTION = "A utility package that has functions to help with comment box. Specifically is has functions that are needed across multiple comment box services."

# Setting up
setup(
    # the name must match the folder name 'verysimplemodule'
    name="comment_box_util",
    version=VERSION,
    author="Jonathan Mucha",
    author_email="<jonathan@coimmentbox.app>",
    description=DESCRIPTION,
    long_description=LONG_DESCRIPTION,
    packages=find_packages(),
    install_requires=[
        # List your dependencies here
        'aio_pika == 9.0.5',
        'aiohttp == 3.8.4',
        'cachetools == 5.2.0',
        'pika == 1.3.1',
        'aiohttp == 3.8.4'
    ],
    keywords=["python", "first package"],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "Programming Language :: Python :: 2",
        "Programming Language :: Python :: 3",
        "Operating System :: MacOS :: MacOS X",
        "Operating System :: Microsoft :: Windows",
    ],
)
