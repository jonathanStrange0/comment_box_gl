from setuptools import setup, find_packages

setup(
    name='comment_box_util',
    version='0.3',
    author='Jonathan Mucha',
    packages=find_packages(),
    install_requires=[
        # List your dependencies here
        'aio_pika == 9.0.5',
        'aiohttp == 3.8.4',
        'cachetools == 5.2.0',
        'pika == 1.3.1',
        'aiohttp' == '3.8.4'
    ],
)
