import setuptools
import os


directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()
    
def package_files(directory):
    paths = []
    for (path, directories, filenames) in os.walk(directory):
        for filename in filenames:
            paths.append(os.path.join('..', path, filename))
    return paths


with open("requirements.txt") as f:
    requirements = f.read().splitlines()


setuptools.setup(
    name='vfrate',
    version='0.1.0',
    description='Rating Tool for High-Speed Video Endoscopy (HSV) Vocal Fold Recordings',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Jonas Donhauser',
    url='https://github.com/donhauser/vfrate',
    packages=[
        'vfrate',
    ],
    package_data={
        '': ['LICENSE']
        + package_files('vfrate/resources')
    },
    include_package_data=True,
    python_requires=">=3.10",
    install_requires=requirements,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Intended Audience :: Developers",
        "Topic :: Multimedia :: Video",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
    ],

)
