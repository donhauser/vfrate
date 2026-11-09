# VFrate

VFrate is a python-based open-source software designed for the systematic, visual assessment of laryngeal high-speed videoendoscopic recordings. It builds upon traditional paper-based forms like Voice-Vibratory Assessment With Laryngeal Imaging (VALI), providing a scalable digital workflow for dataset annotation. VFrate utilizes 3D vocal fold models as interactive visual references on the right side of the screen, dynamically responding to the rater's inputs while the video plays on the left.

### Key Capabilities

- Interactive Visual Features: Includes dedicated widgets for glottal closure types, maximum amplitude, mucosal wave propagation, tissue vibration, and multi-directional supra-glottic obstructions.
- Dynamic Motion Animations: Temporal motion characteristics (phase closure ratio, phase symmetry, and periodic regularity) are implemented as adjustable, standardized animations driven by mathematical sine-wave and exponential series models.
- Subjective Contextualization: Includes meta-features like overall health impression, organic anomalies (e.g., polyps), and technical video quality to improve interpretability.
- Enforced Completeness: Minimizes missing data by blocking progression to the next video in a dataset until all parameters are either rated or explicitly unchecked as unassessable.

### Installation and Usage

You need to clone this repository and install *VFrate* as python module.

```sh
# local installation
pip install -e .
```

#### Usage

The application is started by calling the module:

```sh
python -m vfrate
```

In the first step the programm will ask you to provide a `.csv` or `.xlsx` table, which must contain a video path column. The column should contain valid file paths for each video that you want to include the rating.
It is recommended to advise your raters to save frequently to avoid data-loss. The rating state will be stored in a `.json` file.
The application offers a functionality to export the rating in tabular form, which is recommended for analysis.

### Building the application as .exe

An _.exe_-file can be built using [pyinstaller](https://github.com/pyinstaller/pyinstaller):

```sh
pyinstaller ./vfrate/__main__.py --icon="./vfrate/resources/icon.png"  -n "VFrate" --add-data="./vfrate/resources/*;vfrate/resources/" --add-data="./vfrate/resources/closure/*;vfrate/resources/closure/" --add-data="./vfrate/resources/closure_masks/*;vfrate/resources/closure_masks/" --noconfirm --clean --noconsole --onefile
```

#### Windows fix for pyinstaller

In some cases Windows does not trust the `.exe` file when copied from other computers.
To fix this, download and unpack [pyinstaller](https://github.com/pyinstaller/pyinstaller)
and navigate into the _booloader_ directory on computer where you want to install _VFrate_

```sh
cd path\pyinstaller-develop\bootloader
python ./waf all
cd ..
# install the locally built pyinstaller into the environment
pip install .
```
