# Auto_EQ36

## Introduction

This Python software is build to compute batch EQ3/6 computations with several fluid-rock ratios or several compositions within a ternary system of minerals. It uses PyQt5 to create a Graphic User Interface to interact with the software via an user friendly interface.

<img src="https://github.com/G-Siron/Auto_EQ36/blob/main/Pictures/Interface.png" width=40% height=40%>

## Setup

Once you have cloned or downloaded the repository, navigate through the terminal to the correct folder. It is strongly recommended to install it through a virtual environment to avoid any discrepancies with previsouly installed packages versions that you would need to run other scripts. You can do this inside a virtual environement using venv
```
python3 -m venv venv
```
Then activate the virtual environement
```
# On Mac/Linux:
source venv/bin/activate
# On Windows:
call venv\scripts\activate.bat
```
Then, install all Python packages needed to run ThermotopesC_DEW throught he folowing command
```
pip install requirements.txt
```

## Run ThermotopesC_DEW

To run the program:
```
python Auto_EQ36.py
```

<img src="https://github.com/G-Siron/Auto_EQ36/blob/main/Pictures/Figure_FR_comparison_fluid.png" width=40% height=40%><img src="https://github.com/G-Siron/Auto_EQ36/blob/main/Pictures/Figure_FR_comparison_2variables.png" width=40% height=40%>
