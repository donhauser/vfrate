# VFrate

Qt-based application for rating HSV recordings based on Voice-Vibratory Assessment With Laryngeal Imaging (VALI).

### Development with conda

```sh
conda create -n vfrate "python<3.14"
conda activate vfrate
# in this directory
pip install -e .
```

### Building the application as .exe

The application can be built as _.exe_-file using [pyinstaller](https://github.com/pyinstaller/pyinstaller).

```sh
pyinstaller ./vfrate/__main__.py --icon="./vfrate/resources/icon.png"  -n "VFrate" --add-data="./vfrate/resources/*;vfrate/resources/" --add-data="./vfrate/resources/closure/*;vfrate/resources/closure/" --add-data="./vfrate/resources/closure_masks/*;vfrate/resources/closure_masks/" --noconfirm --clean --noconsole --onefile
```

#### Windows fix for pyinstaller

Download and unpack [pyinstaller](https://github.com/pyinstaller/pyinstaller)
and navigate into the _booloader_ directory

```sh
cd path\pyinstaller-develop\bootloader
python ./waf all
cd ..
# install the locally built pyinstaller into the environment
pip install .
```
