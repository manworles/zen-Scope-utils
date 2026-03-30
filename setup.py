#!/usr/bin/env python3
"""Setup configuration for zen-Scope-utils."""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='zen-scope-utils',
    version='1.0.0',
    author='zen-Scope-utils contributors',
    description='Multi-chain DeFi analytics and gas price monitor',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/zen-scope-utils',
    license='MIT',
    packages=find_packages(),
    python_requires='>=3.9',
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'zen-scope-utils=main:cli',
        ],
    },
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Intended Audience :: Developers',
        'Intended Audience :: Financial and Insurance Industry',
        'License :: OSI Approved :: MIT License',
        'Natural Language :: English',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Office/Business :: Financial',
        'Topic :: Software :: Libraries :: Python Modules',
    ],
    keywords='defi crypto gas-prices tvl polygon celo zksync analytics',
    project_urls={
        'Bug Reports': 'https://github.com/yourusername/zen-scope-utils/issues',
        'Documentation': 'https://github.com/yourusername/zen-scope-utils#readme',
        'Source Code': 'https://github.com/yourusername/zen-scope-utils',
    },
    include_package_data=True,
    zip_safe=False,
)