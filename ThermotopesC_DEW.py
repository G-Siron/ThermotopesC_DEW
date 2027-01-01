# -*- coding: utf-8 -*-
import eq6_output
import EQ6_species_list_Mode2
import EQ6_species_list
import EQ36_Automate_Layout
import Auto_ter_EQ36
import Auto_ter_EQ36_noEQ3
import Auto_ter_EQ36_Special_reactant
import Auto_ter_EQ36_Special_reactant_noEQ3
import Auto_FR_EQ36
import Auto_iso_EQ36_CO2
import Auto_iso_EQ36_CH4
import os
import ternary
import pandas as pd
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox, QWidget, QCheckBox, QFileDialog, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, QRect, QCoreApplication
import sys
from tqdm import tqdm
import matplotlib
matplotlib.use('Qt5Agg')



class EQ6_species_Mode2_Window(QWidget, EQ6_species_list_Mode2.Ui_Form):
    """Class to show the list of species from teh EQ6 run"""

    def __init__(self, reactants, solid_solutions, species_concs, elements, pH, fO2):
        super(self.__class__, self).__init__()
        self.setupUi(self)

        self.reactants_Mode2 = reactants
        self.solid_solutions_Mode2 = solid_solutions
        self.species_concs_Mode2 = species_concs
        self.elements_Mode2 = elements
        self.pH_Mode2 = pH
        self.fO2_Mode2 = fO2

        # Populate the window with checkboxes
        self.label_minerals = QLabel("Mineral list")
        self.gridLayout_mode2.addWidget(self.label_minerals, 0, 0)
        # self.reactants_Mode2 = self.reactants_Mode2.drop(['log days reac.', 'time, d reac.', 'log zi', 'F-R ratio'], axis=1)
        # self.solid_solutions_Mode2 = self.solid_solutions_Mode2.drop(['log zi', 'F-R ratio'], axis=1)
        # self.species_concs_Mode2 = self.species_concs_Mode2.drop(['index', 'F-R ratio'], axis=1)
        # self.elements_Mode2 = self.elements_Mode2.drop(['Log zi', 'F-R ratio'], axis=1)
        self.list_mineral = self.reactants_Mode2.columns
        self.list_solid_solutions = self.solid_solutions_Mode2.columns
        self.list_species_concs = self.species_concs_Mode2.columns
        self.list_element = self.elements_Mode2.columns
        for i in range(len(self.list_mineral)):
            self.checkBox_minerals = QCheckBox(self.list_mineral[i])
            self.checkBox_minerals.setCheckState(Qt.Unchecked)
            self.gridLayout_mode2.addWidget(self.checkBox_minerals, i+1, 0)
        if not self.solid_solutions_Mode2.empty:
            self.label_solid_sol = QLabel("Solid solution list")
            self.gridLayout_mode2.addWidget(
                self.label_solid_sol, len(self.reactants_Mode2.columns)+3, 0)
            for j in range(len(self.list_solid_solutions)):
                self.checkBox_solid_sol = QCheckBox(
                    self.list_solid_solutions[j])
                self.checkBox_solid_sol.setCheckState(Qt.Unchecked)
                self.gridLayout_mode2.addWidget(self.checkBox_solid_sol)
        self.label_aq_species = QLabel("Aqueous species list")
        self.gridLayout_mode2.addWidget(self.label_aq_species, 0, 1)
        for k in range(len(self.list_species_concs)):
            self.checkBox_species = QCheckBox(self.list_species_concs[k])
            self.checkBox_species.setCheckState(Qt.Unchecked)
            self.gridLayout_mode2.addWidget(self.checkBox_species, k+1, 1)
        self.label_elements = QLabel("Dissolved elements list")
        self.gridLayout_mode2.addWidget(self.label_elements, 0, 2)
        for l in range(len(self.list_element)):
            self.checkBox_elements = QCheckBox(self.list_element[l])
            self.checkBox_elements.setCheckState(Qt.Unchecked)
            self.gridLayout_mode2.addWidget(self.checkBox_elements, l+1, 2)


class EQ6_species_Window(QWidget, EQ6_species_list.Ui_Form):
    """Class to show the list of species from the EQ6 run"""

    def __init__(self):
        super(self.__class__, self).__init__()
        self.setupUi(self)
        # Select the folder in which to read the EQ6 output and tab files
        # Specify the folder where the outputs of EQ6 are located
        self.pushButton_folder_EQ6_outputs.clicked.connect(
            self.folder_browse_EQ6_outputs)

        # Fluid-rock ratios tab signals
        self.logzi_to_plot = -1  # Default value for the logzi to plot for Mode 2
        self.lineEdit_selection_run.editingFinished.connect(
            self.Run_selection)  # Select which run do you want to display
            
        # Display the matplotlib window with the plot
        self.pushButton_plot.clicked.connect(self.Plot_EQ6)
        self.comboBox_nb_variables.activated.connect(self.nb_variables)
        self.comboBox_mode_selection.activated.connect(self.Mode)
        self.comboBox_type_variables_var1.activated.connect(self.Vartype1)
        self.comboBox_type_variables_var2.activated.connect(self.Vartype2)
        self.comboBox_var1_name.activated.connect(self.GetVar1)
        self.comboBox_var2_name.activated.connect(self.GetVar2)
        self.pushButton_read_mode2.clicked.connect(self.Read_EQ6_outputs_mode2)
        self.comboBox_logzi.activated.connect(self.selection_logzi)
        self.checkBox_xlim.stateChanged.connect(self.set_xlim)
        self.lineEdit_xlim.editingFinished.connect(self.get_xlim)
        self.pushButton_species_selection.clicked.connect(
            self.species_selection_mode_2, self.logzi_to_plot)  # Display the matplotlib window with the plot

        # Check if boxes have already been displayed to remove them before displaying a new fluid-rock ratio
        self.Layout_exist = 0
        self.plot_mode = 1  # Default plot mode for comparison of different fluid-rock ratios

        # Default number of variable to plot for mode 1 of comparison of different fluid-rock ratios
        self.nb_variables_to_plot = 1
        self.xlim_value = 0  # Default value for the x axis for Mode 2

        # Ternary tab signals
        self.setMaxValueParam = 0   # Default value = 0, no user specified value for the maximum value
        self.setDiffValueParam = 0  # Default value = 0, do not plot the difference by default
        self.pushButton_read.clicked.connect(self.Read_EQ6_outputs)
        self.comboBox_type_variables_ter.activated.connect(self.Vartype)
        self.comboBox_logzi_ter.activated.connect(self.selection_logzi_ter)
        self.comboBox_var_ter.activated.connect(self.GetVar)
        self.pushButton_animation.clicked.connect(self.animation)
        self.checkBox_maxValue_ter.stateChanged.connect(self.enable_MaxValue)
        self.lineEdit_maxValue_ter.editingFinished.connect(self.SetMaxValue)
        self.checkBox_DiffVal_ter.stateChanged.connect(self.enable_DiffValue)

    def Vartype(self, type_index):
        """ Selection function for the type of the
        compositional variable to plot for the ternary """
        self.comboBox_var_ter.clear()
        if self.comboBox_type_variables_ter.itemText(type_index) == "Aqueous species":
            self.PopulateAqueous()
            self.variable = 1
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'Minerals':
            self.PopulateMinerals()
            self.variable = 2
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'Solid solution proportion':
            self.PopulateSolidSol()
            self.variable = 3
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'pH':
            self.variable = 4
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'fO2':
            self.variable = 5
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'Dissolved elements':
            self.PopulateDissolvedElements()
            self.variable = 6
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'Solvent mass':
            self.variable = 7
        elif self.comboBox_type_variables_ter.itemText(type_index) == 'Isotopes':
            self.PopulateIsotopes()
            self.variable = 8

    def PopulateAqueous(self):
        """ Populate the combobox with the aqueous species names for the ternary """
        for i in range(len(self.species_concs_to_show.columns)):
            self.comboBox_var_ter.addItem(
                self.species_concs_to_show.columns[i])

    def PopulateMinerals(self):
        """ Populate the combobox with the mineral names for the ternary """
        for i in range(len(self.minerals_to_show.columns)):
            self.comboBox_var_ter.addItem(self.minerals_to_show.columns[i])

    def PopulateSolidSol(self):
        """ Populate the combobox with the solid solution names for the ternary """
        for i in range(len(self.solid_solutions_to_show.columns)):
            self.comboBox_var_ter.addItem(
                self.solid_solutions_to_show.columns[i])
            
    def PopulateDissolvedElements(self):
        """ Populate the combobox with the element names for the ternary """
        for i in range(len(self.elements_to_show.columns)):
            self.comboBox_var_ter.addItem(
                self.elements_to_show.columns[i])
    
    def PopulateIsotopes(self):
        """ Populate the combobox with the element names for the ternary """
        for i in range(len(self.elements_to_show.columns)):
            self.comboBox_var_ter.addItem(
                self.IsotopicData_to_show.columns[i])

    def GetVar(self, name_arg):
        # Get the logzi to plot
        self.var_to_plot = self.comboBox_var_ter.itemText(name_arg)
    
    def enable_MaxValue(self, state):
        """ Enable the lineEdit to enter the maximum value for the ternary plot """
        if state == Qt.Checked:
            self.lineEdit_maxValue_ter.setEnabled(True)
            self.setMaxValueParam = 1
        else:
            self.lineEdit_maxValue_ter.setEnabled(False)
            self.setMaxValueParam = 0

    def enable_DiffValue(self, state):
        """ Plot the difference between the selected log zi and the first log zi 
        for the selected variable for the ternary plot """
        if state == Qt.Checked:
            self.setDiffValueParam = 1
        else:
            self.setDiffValueParam = 0
    
    def SetMaxValue(self):
        """ Get which value use as maximum for the ternary plot """
        self.MaxValueTernary = self.lineEdit_maxValue_ter.text()

    def selection_logzi_ter(self, logzi_index):
        """ Selection of the log zi to plot for the ternary """
        self.logzi_to_plot = None
        if self.comboBox_logzi_ter.itemText(logzi_index) == 'Last':
            self.logzi_to_plot = -1
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '2nd to last':
            self.logzi_to_plot = -2
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '3rd to last':
            self.logzi_to_plot = -3
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '4th to last':
            self.logzi_to_plot = -4
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '5th to last':
            self.logzi_to_plot = -5
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '6th to last':
            self.logzi_to_plot = -6
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '7th to last':
            self.logzi_to_plot = -7
        elif self.comboBox_logzi_ter.itemText(logzi_index) == '8th to last':
            self.logzi_to_plot = -8

    def Read_EQ6_outputs(self):
        """ Read the tab and output files from the folder for ternary computations """
        self.df = pd.read_csv(
            self.path_folder_EQ6_outputs+'/List_proportions.csv')
        self.runs = self.df['Run #']

        # Get the correct names for each corner
        self.name_A = self.df.columns[1]
        self.name_B = self.df.columns[2]
        self.name_C = self.df.columns[3]

        # Get the ternary coordinates
        self.A = self.df[self.name_A]
        self.B = self.df[self.name_B]
        self.C = self.df[self.name_C]

        # Creates the ternary points
        self.points = []
        for i in range(len(self.A)):
            self.points.append([self.A[i], self.B[i], self.C[i]])

        # Look if the csv files are already present in the folder
        if os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_modes.csv') == True:
            # Read the csv files that have already been saved
            self.minerals_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Mineral_modes.csv')
            if os.path.exists(self.path_folder_EQ6_outputs+'/Solid_solutions.csv') == True:
                self.solid_solutions_to_show = pd.read_csv(
                    self.path_folder_EQ6_outputs + '/Solid_solutions.csv')
            else:
                self.comboBox_type_variables_ter.removeItem(3)
            self.species_concs_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Aqueous_species_conc.csv')
            self.elements_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Dissolved_elements.csv')
            self.pH_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/pH.csv')
            self.fO2_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/fO2.csv')
            self.Mass_solvent_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Mass_Solvent.csv')
            try:
                self.IsotopicData_to_show = pd.read_csv(
                    self.path_folder_EQ6_outputs + '/Isotopic_Data.csv')
            except:
                pass

        elif os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_mode.csv') == False:
            # List of compositional variables
            self.minerals_tot = []                  # Mineral modes
            self.products_tot = []                  # Mineral product moles created
            self.reactants_tot = []                 # Mineral reactants moles destroyed
            self.solid_solutions_tot = []           # Solid solution proportions
            self.species_concs_tot = []             # Aqueous species log conc
            self.elements_tot = []                  # Dissolved elements
            self.solids_tot = []                    # Created and destroyed solids
            self.pH_tot = []                        # pH
            self.fO2_tot = []                       # fO2
            self.Mass_solvent_tot = []              # mass of solvent
            for i in tqdm(range(len(self.A))):

                # Update the progress bar
                Advance = 100 * i / len(self.runs)
                self.progressBar_read.setValue(int(Advance))

                # Reads the data using the output_eq6 class and the Mode_computation script
                self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                   output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
                self.Mode_minerals = self.output.modes
                self.Mode_minerals = self.Mode_minerals.drop(
                    ['log days reac.', 'time, d reac.'], axis=1)
                try:
                    self.minerals = self.output.minerals
                except:
                    pass
                self.destroyed_reactants = self.output.destroyed_reactants
                self.solid_solutions = self.output.solid_solutions
                self.elements = self.output.elements
                self.species_concs = self.output.species_concs
                self.logzi = np.array(self.output.table_pH.index)
                self.pH_out = self.output.pH
                self.T = self.output.T
                self.fO2_out = self.output.fO2
                self.MassSolvent_out = self.output.MassSolvent

                # Add a column with the run # for each dataframe
                self.Mode_minerals['Run #'] = self.runs.iloc[i] * \
                    np.ones(len(self.Mode_minerals))
                try:
                    self.minerals['Run #'] = self.runs.iloc[i] * \
                        np.ones(len(self.minerals))
                except:
                    pass
                self.destroyed_reactants['Run #'] = self.runs.iloc[i] * \
                    np.ones(len(self.destroyed_reactants))
                try:
                    self.solid_solutions['Run #'] = self.runs.iloc[i] * \
                        np.ones(len(self.solid_solutions))
                except:
                    pass
                self.elements['Run #'] = self.runs.iloc[i] * \
                    np.ones(len(self.elements))
                self.species_concs['Run #'] = self.runs.iloc[i] * \
                    np.ones(len(self.species_concs))
                runs_fO2 = np.array(
                    np.ones(len(self.fO2_out)) * self.runs.iloc[i])
                runs_pH = np.array(np.ones(len(self.pH_out))
                                   * self.runs.iloc[i])
                self.pH = pd.DataFrame(
                    {'logzi': self.pH_out.index, 'pH': self.pH_out.values})
                self.fO2 = pd.DataFrame(
                    {'logzi': self.fO2_out.index, 'fO2': self.fO2_out.values})
                self.fO2 = self.fO2.assign(Run_nb=runs_fO2)
                self.pH = self.pH.assign(Run_nb=runs_pH)
                self.fO2 = self.fO2.rename(columns={'Run_nb': 'Run #'})
                self.pH = self.pH.rename(columns={'Run_nb': 'Run #'})
                self.MassSolvent_out['Run #'] = self.runs.iloc[i] * \
                    np.ones(len(self.MassSolvent_out))

                # Select the aqueous species that have concentrations above 10E-5
                self.species_concs_show = self.species_concs
                col_keep = []
                for m in self.species_concs_show.columns:
                    self.species_concs_show.loc[self.species_concs_show[m]
                                                >= -5, m + 'thh'] = 'True'
                    self.species_concs_show.loc[self.species_concs_show[m]
                                                < -5, m + 'thh'] = 'False'
                    for i in self.species_concs_show[m + 'thh']:
                        if i == 'True':
                            col_keep.append(m)
                col_keep = list(dict.fromkeys(col_keep))
                self.species_concs_show = self.species_concs_show[col_keep]

                # Append the dataframes
                self.Mode_minerals = self.Mode_minerals.reset_index()
                self.minerals_tot.append(self.Mode_minerals)
                try:
                    self.products_tot.append(self.minerals)
                except:
                    pass
                self.reactants_tot.append(self.destroyed_reactants)
                self.solid_solutions_tot.append(self.solid_solutions)
                self.species_concs_tot.append(self.species_concs_show)
                self.elements_tot.append(self.elements)
                self.pH_tot.append(self.pH)
                self.fO2_tot.append(self.fO2)
                self.Mass_solvent_tot.append(self.MassSolvent_out)

            # Concatenate the dataframes from each runs into a single dataframe
            self.minerals_to_show = pd.concat(self.minerals_tot)
            try:
                self.products_to_show = pd.concat(self.products_tot)
            except:
                pass
            self.reactants_to_show = pd.concat(self.reactants_tot)
            try:
                self.solid_solutions_to_show = pd.concat(self.solid_solutions_tot)
            except:
                pass
            self.species_concs_to_show = pd.concat(self.species_concs_tot)
            self.elements_to_show = pd.concat(self.elements_tot)
            self.pH_to_show = pd.concat(self.pH_tot)
            self.fO2_to_show = pd.concat(self.fO2_tot)
            self.Mass_solvent_to_show = pd.concat(self.Mass_solvent_tot)

            # Fill the empty cells of the dataframes
            self.minerals_to_show = self.minerals_to_show.fillna(0)
            self.minerals_to_show['logzi'] = self.fO2_to_show['logzi']
            # self.Mode_minerals = self.Mode_minerals.drop(['log zi prod.', 'log zi reac.'], axis=1)
            try:
                self.solid_solutions_to_show = self.solid_solutions_to_show.fillna(0)
            except:
                pass
            self.species_concs_to_show = self.species_concs_to_show.fillna(-5)

            # Checks if the solid solution DataFrame has an entry for each run
            # if not, creates lines for each missing run with 0 for each end-member
            Runs_SS = list(dict.fromkeys(self.solid_solutions_to_show['Run #']))
            if len(Runs_SS) < len(self.df):
                MissingRuns = list(set(self.df['Run #']) - set(Runs_SS))
                FillingData = []
                for j in MissingRuns:
                    FillData = [np.zeros(len(self.solid_solutions_to_show.columns)),np.zeros(len(self.solid_solutions_to_show.columns))]
                    df2 = pd.DataFrame(data=FillData,columns=self.solid_solutions_to_show.columns)
                    for n in range(len(self.solid_solutions_to_show.columns)):
                        if self.solid_solutions_to_show.columns[n] == 'log zi':
                            df2['log zi'].iloc[0] = -999
                        elif self.solid_solutions_to_show.columns[n] == 'Run #':
                            df2['Run #'].iloc[0] = j
                        else:
                            df2[self.solid_solutions_to_show.columns[n]].iloc[0] = 0
                    FillingData.append(df2)
                AddData = pd.concat(FillingData)
                AddData = AddData[AddData['log zi'] == -999]
                SolidSol = pd.concat([self.solid_solutions_to_show, AddData])
                self.solid_solutions_to_show = SolidSol

            # Save the dataframes into csv files
            self.minerals_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Mineral_modes.csv', index=False)
            try:
                self.products_to_show.to_csv(
                    self.path_folder_EQ6_outputs + '/Moles_products.csv', index=False)
            except:
                pass
            self.reactants_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Moles_reactants.csv', index=False)
            try:
                self.solid_solutions_to_show.to_csv(
                    self.path_folder_EQ6_outputs + '/Solid_solutions.csv', index=False)
            except:
                pass
            self.species_concs_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Aqueous_species_conc.csv', index=False)
            self.elements_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Dissolved_elements.csv', index=False)
            self.pH_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/pH.csv', index=False)
            self.fO2_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/fO2.csv', index=False)
            self.Mass_solvent_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Mass_Solvent.csv', index=False)

    def folder_browse_EQ6_outputs(self):
        """ Path for the folder where EQ6 outputs files are located """
        self.path_folder_EQ6_outputs = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ6 outputs files", "Desktop")

    def Run_selection(self):
        """ Update which run is selected and reads the corresponding EQ6 output file"""
        self.selected_run = self.lineEdit_selection_run.text()

        if self.Layout_exist == 1:
            # Clears the window of any boxes from a previous selection
            for i in reversed(range(self.gridLayout.count())):
                self.gridLayout.itemAt(i).widget().setParent(None)

        if os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_modes.csv') == True:
            print('It did not tried to read stuff')
            # Read the csv files that have already been saved
            self.minerals_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Mineral_modes.csv')
            if os.path.exists(self.path_folder_EQ6_outputs+'/Solid_solutions.csv') == True:
                self.solid_solutions_to_show = pd.read_csv(
                    self.path_folder_EQ6_outputs + '/Solid_solutions.csv')
            # else:
            #     self.comboBox_type_variables_ter.removeItem(3)
            self.species_concs_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Aqueous_species_conc.csv')
            self.elements_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Dissolved_elements.csv')
            self.pH_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/pH.csv')
            self.fO2_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/fO2.csv')

            
            self.Mode_minerals = self.minerals_to_show[self.minerals_to_show['Run #'] == float(self.selected_run)]
            self.solid_solutions = self.solid_solutions_to_show[self.solid_solutions_to_show['Run #'] == float(self.selected_run)]
            self.elements = self.elements_to_show[self.elements_to_show['Run #'] == float(self.selected_run)]
            self.pH_show = self.pH_to_show[self.pH_to_show['Run #'] == float(self.selected_run)]
            self.pH = self.pH_show['pH']
            self.fO2_show = self.fO2_to_show[self.fO2_to_show['Run #'] == float(self.selected_run)]
            self.fO2 = self.fO2_show['fO2']
            self.species_concs_show = self.species_concs_to_show[self.species_concs_to_show['Run #'] == float(self.selected_run)]
            self.logzi = np.array(self.pH_show['logzi'])

        elif os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_mode.csv') == False:
            # Reads the corresponding EQ6 output file
            self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(self.selected_run),
                                            output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(self.selected_run))
            self.Mode_minerals = self.output.modes
            self.Mode_minerals = self.Mode_minerals.drop(
                ['log days reac.', 'time, d reac.', 'log zi prod.', 'log zi reac.'], axis=1)
            self.Mode_minerals = self.Mode_minerals.reset_index()
            self.Mode_minerals = self.Mode_minerals.rename({'log zi': 'logzi'}, axis='columns')
            self.solid_solutions = self.output.solid_solutions
            self.elements = self.output.elements
            self.species_concs = self.output.species_concs
            self.solids = self.output.created_and_destroyed
            self.solids = self.solids.drop(['log days', 'time, d'], axis=1)
            self.logzi = np.array(self.output.table_pH.index)
            self.pH = np.array(self.output.pH)
            self.T = np.array(self.output.T)
            self.fO2 = np.array(self.output.fO2)


            # Select the aqueous species that have concentrations above 10E-5
            self.species_concs_show = self.species_concs
            col_keep = []
            for m in self.species_concs_show.columns:
                self.species_concs_show.loc[self.species_concs_show[m]
                                            >= -5, m + 'thh'] = 'True'
                self.species_concs_show.loc[self.species_concs_show[m]
                                            < -5, m + 'thh'] = 'False'
                for i in self.species_concs_show[m + 'thh']:
                    if i == 'True':
                        col_keep.append(m)
            col_keep = list(dict.fromkeys(col_keep))
            self.species_concs_show = self.species_concs_show[col_keep]

        # Populate the window with checkboxes
        self.Layout_exist = 1
        self.label_minerals = QLabel("Mineral list")
        self.gridLayout.addWidget(self.label_minerals, 0, 0)
        for i in range(len(self.Mode_minerals.columns)):
            self.checkBox_minerals = QCheckBox(self.Mode_minerals.columns[i])
            self.checkBox_minerals.setCheckState(Qt.Unchecked)
            self.gridLayout.addWidget(self.checkBox_minerals, i+1, 0)
        try:
            self.label_solid_sol = QLabel("Solid solution list")
            self.gridLayout.addWidget(self.label_solid_sol, len(
                self.Mode_minerals.columns)+3, 0)
            for j in range(len(self.solid_solutions.columns)):
                self.checkBox_solid_sol = QCheckBox(
                    self.solid_solutions.columns[j])
                self.checkBox_solid_sol.setCheckState(Qt.Unchecked)
                self.gridLayout.addWidget(self.checkBox_solid_sol)
        except:
            pass
        self.label_aq_species = QLabel("Aqueous species list")
        self.gridLayout.addWidget(self.label_aq_species, 0, 1)
        for k in range(len(self.species_concs_show.columns)):
            self.checkBox_species = QCheckBox(
                self.species_concs_show.columns[k])
            self.checkBox_species.setCheckState(Qt.Unchecked)
            self.gridLayout.addWidget(self.checkBox_species, k+1, 1)
        self.label_elements = QLabel("Dissolved elements list")
        self.gridLayout.addWidget(self.label_elements, 0, 2)
        for l in range(len(self.elements.columns)):
            self.checkBox_elements = QCheckBox(self.elements.columns[l])
            self.checkBox_elements.setCheckState(Qt.Unchecked)
            self.gridLayout.addWidget(self.checkBox_elements, l+1, 2)

        self.tabWidget.update()

    def Mode(self, mode_index):
        if self.comboBox_mode_selection.itemText(mode_index) == 'Use reaction progress as independent variable':
            self.plot_mode = 1
            self.checkBox_xlim.setEnabled(True)
            self.lineEdit_xlim.setEnabled(False)
            if self.nb_variables_to_plot == 1:
                self.label_title_mode_1.setEnabled(True)
                self.label_nb_variables.setEnabled(True)
                self.label_variable_1.setEnabled(True)
                self.label_variable_2.setEnabled(False)
                self.comboBox_nb_variables.setEnabled(True)
                self.comboBox_type_variables_var1.setEnabled(True)
                self.comboBox_type_variables_var2.setEnabled(False)
                self.comboBox_var1_name.setEnabled(True)
                self.comboBox_var2_name.setEnabled(False)
            elif self.nb_variables_to_plot == 2:
                self.label_title_mode_1.setEnabled(True)
                self.label_nb_variables.setEnabled(True)
                self.label_variable_1.setEnabled(True)
                self.label_variable_2.setEnabled(True)
                self.comboBox_nb_variables.setEnabled(True)
                self.comboBox_type_variables_var1.setEnabled(True)
                self.comboBox_type_variables_var2.setEnabled(True)
                self.comboBox_var1_name.setEnabled(True)
                self.comboBox_var2_name.setEnabled(True)
            self.label_title_mode_2.setEnabled(False)
            self.label_selection_logzi.setEnabled(False)
            self.label_species_selection.setEnabled(False)
            self.comboBox_logzi.setEnabled(False)
            self.pushButton_species_selection.setEnabled(False)
        else:
            self.plot_mode = 2
            self.label_title_mode_2.setEnabled(True)
            self.label_selection_logzi.setEnabled(True)
            self.label_species_selection.setEnabled(True)
            self.comboBox_logzi.setEnabled(True)
            self.pushButton_species_selection.setEnabled(True)
            self.label_title_mode_1.setEnabled(False)
            self.label_nb_variables.setEnabled(False)
            self.label_variable_1.setEnabled(False)
            self.label_variable_2.setEnabled(False)
            self.comboBox_nb_variables.setEnabled(False)
            self.comboBox_type_variables_var1.setEnabled(False)
            self.comboBox_type_variables_var2.setEnabled(False)
            self.comboBox_var1_name.setEnabled(False)
            self.comboBox_var2_name.setEnabled(False)
            self.checkBox_xlim.setEnabled(False)
            self.lineEdit_xlim.setEnabled(False)

    def nb_variables(self, variable_index):
        if self.comboBox_nb_variables.itemText(variable_index) == '1 variable':
            self.nb_variables_to_plot = 1
            self.label_variable_2.setEnabled(False)
            self.comboBox_type_variables_var2.setEnabled(False)
            self.comboBox_var2_name.setEnabled(False)
        elif self.comboBox_nb_variables.itemText(variable_index) == '2 variable':
            self.nb_variables_to_plot = 2
            self.label_variable_2.setEnabled(True)
            self.comboBox_type_variables_var2.setEnabled(True)
            self.comboBox_var2_name.setEnabled(True)

    def Read_EQ6_outputs_mode2(self):
        """ Read the tab and output files from the folder """
        self.df = pd.read_csv(
            self.path_folder_EQ6_outputs+'/List_F-R_ratios.csv')
        self.runs = self.df['Run #']
        self.FR_ratios = self.df['Fluid-rock ratios']

        # Look if the csv files are already present in the folder
        if os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_modes.csv') == True:
            # Read the csv files that have already been saved
            self.minerals_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Mineral_modes.csv')
            self.solid_solutions_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Solid_solutions.csv')
            self.species_concs_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Aqueous_species_conc.csv')
            self.elements_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/Dissolved_elements.csv')
            self.pH_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/pH.csv')
            self.fO2_to_show = pd.read_csv(
                self.path_folder_EQ6_outputs + '/fO2.csv')

        elif os.path.exists(self.path_folder_EQ6_outputs+'/Mineral_mode.csv') == False:
            # List of compositional variables
            # Minerals (both reactants and products)
            self.minerals_tot = []
            self.solid_solutions_tot = []           # Solid solution proportions
            self.species_concs_tot = []             # Aqueous species log conc
            self.elements_tot = []                  # Dissolved elements
            self.solids_tot = []                    # Created and destroyed solids
            self.pH_tot = []                        # pH
            self.fO2_tot = []                       # fO2
            for i in tqdm(range(len(self.runs))):

                # Reads the data using the output_eq6 class and the Mode_computation script
                self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                   output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
                self.Mode_minerals = self.output.modes
                self.solid_solutions = self.output.solid_solutions
                self.Mode_minerals = self.Mode_minerals.drop(
                    ['log days reac.', 'time, d reac.'], axis=1)
                self.elements = self.output.elements
                self.species_concs = self.output.species_concs
                self.logzi = np.array(self.output.table_pH.index)
                self.pH_out = self.output.pH
                self.T = self.output.T
                self.fO2_out = self.output.fO2
                self.Mode_minerals.reset_index(inplace=True)
                self.solid_solutions.reset_index(inplace=True)
                self.elements.reset_index(inplace=True)
                self.species_concs.reset_index(inplace=True)

                # Add a column with the run # for each dataframe
                self.Mode_minerals['F-R ratio'] = self.runs.iloc[i] * \
                    np.ones(len(self.Mode_minerals))
                self.solid_solutions['F-R ratio'] = self.runs.iloc[i] * \
                    np.ones(len(self.solid_solutions))
                self.elements['F-R ratio'] = self.runs.iloc[i] * \
                    np.ones(len(self.elements))
                self.species_concs['F-R ratio'] = self.runs.iloc[i] * \
                    np.ones(len(self.species_concs))
                runs_fO2 = np.array(
                    np.ones(len(self.fO2_out)) * self.runs.iloc[i])
                runs_pH = np.array(np.ones(len(self.pH_out))
                                   * self.runs.iloc[i])
                self.pH = pd.DataFrame(
                    {'log zi': self.pH_out.index, 'pH': self.pH_out.values})
                self.fO2 = pd.DataFrame(
                    {'log zi': self.fO2_out.index, 'fO2': self.fO2_out.values})
                self.fO2 = self.fO2.assign(FR_ratio=runs_fO2)
                self.pH = self.pH.assign(FR_ratio=runs_pH)
                self.fO2 = self.fO2.rename(columns={'FR_ratio': 'F-R ratio'})
                self.pH = self.pH.rename(columns={'FR_ratio': 'F-R ratio'})

                # Select the aqueous species that have concentrations above 10E-5
                self.species_concs_show = self.species_concs
                col_keep = []
                for m in self.species_concs_show.columns:
                    self.species_concs_show.loc[self.species_concs_show[m]
                                                >= -5, m + 'thh'] = 'True'
                    self.species_concs_show.loc[self.species_concs_show[m]
                                                < -5, m + 'thh'] = 'False'
                    for i in self.species_concs_show[m + 'thh']:
                        if i == 'True':
                            col_keep.append(m)
                col_keep = list(dict.fromkeys(col_keep))
                self.species_concs_show = self.species_concs_show[col_keep]

                # Append the dataframes
                self.minerals_tot.append(self.Mode_minerals)
                self.solid_solutions_tot.append(self.solid_solutions)
                self.species_concs_tot.append(self.species_concs_show)
                self.elements_tot.append(self.elements)
                self.pH_tot.append(self.pH)
                self.fO2_tot.append(self.fO2)

            # Concatenate the dataframes from each runs into a single dataframe
            self.minerals_to_show = pd.concat(self.minerals_tot)
            self.solid_solutions_to_show = pd.concat(self.solid_solutions_tot)
            self.species_concs_to_show = pd.concat(self.species_concs_tot)
            self.elements_to_show = pd.concat(self.elements_tot)
            self.pH_to_show = pd.concat(self.pH_tot)
            self.fO2_to_show = pd.concat(self.fO2_tot)

            # Fill the empty cells of the dataframes
            self.minerals_to_show = self.minerals_to_show.fillna(0)
            self.species_concs_to_show = self.species_concs_to_show.fillna(-5)

            # Save the dataframes into csv files
            self.minerals_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Mineral_modes.csv', index=False)
            self.solid_solutions_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Solid_solutions.csv', index=False)
            self.species_concs_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Aqueous_species_conc.csv', index=False)
            self.elements_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/Dissolved_elements.csv', index=False)
            self.pH_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/pH.csv', index=False)
            self.fO2_to_show.to_csv(
                self.path_folder_EQ6_outputs + '/fO2.csv', index=False)

    def Vartype1(self, type_index):
        self.comboBox_var1_name.clear()
        if self.comboBox_type_variables_var1.itemText(type_index) == "Aqueous species":
            self.PopulateAqueous_var1()
            self.variable_var1 = 1
        elif self.comboBox_type_variables_var1.itemText(type_index) == 'Minerals':
            self.PopulateMinerals_var1()
            self.variable_var1 = 2
        elif self.comboBox_type_variables_var1.itemText(type_index) == 'Solid solution proportion':
            self.PopulateSolidSol_var1()
            self.variable_var1 = 3
        elif self.comboBox_type_variables_var1.itemText(type_index) == 'Dissolved elements':
            self.PopulateElements_var1()
            self.variable_var2 = 4
        elif self.comboBox_type_variables_var1.itemText(type_index) == 'pH':
            self.variable_var1 = 5
        elif self.comboBox_type_variables_var1.itemText(type_index) == 'fO2':
            self.variable_var1 = 6

    def PopulateAqueous_var1(self):
        # Populate the combobox for variable 1 with the aqueous species names
        for i in range(len(self.species_concs_to_show.columns)):
            self.comboBox_var1_name.addItem(
                self.species_concs_to_show.columns[i])

    def PopulateMinerals_var1(self):
        # Populate the combobox for variable 1 with the mineral names
        for i in range(len(self.minerals_to_show.columns)):
            self.comboBox_var1_name.addItem(self.minerals_to_show.columns[i])

    def PopulateSolidSol_var1(self):
        # Populate the combobox for variable 1 with the solid solution names
        for i in range(len(self.solid_solutions_to_show.columns)):
            self.comboBox_var1_name.addItem(
                self.solid_solutions_to_show.columns[i])

    def PopulateElements_var1(self):
        # Populate the combobox for variable 1 with the solid solution names
        for i in range(len(self.elements_to_show.columns)):
            self.comboBox_var1_name.addItem(self.elements_to_show.columns[i])

    def GetVar1(self, name_arg):
        # Get the variable name to plot for variable 1
        self.name_var1_to_plot = self.comboBox_var1_name.itemText(name_arg)

    def Vartype2(self, type_index):
        self.comboBox_var2_name.clear()
        if self.comboBox_type_variables_var2.itemText(type_index) == "Aqueous species":
            self.PopulateAqueous_var2()
            self.variable_var2 = 1
        elif self.comboBox_type_variables_var2.itemText(type_index) == 'Minerals':
            self.PopulateMinerals_var2()
            self.variable_var2 = 2
        elif self.comboBox_type_variables_var2.itemText(type_index) == 'Solid solution proportion':
            self.PopulateSolidSol_var2()
            self.variable_var2 = 3
        elif self.comboBox_type_variables_var2.itemText(type_index) == 'Dissolved element':
            self.PopulateElements_var2()
            self.variable_var2 = 4
        elif self.comboBox_type_variables_var2.itemText(type_index) == 'pH':
            self.variable_var2 = 5
        elif self.comboBox_type_variables_var2.itemText(type_index) == 'fO2':
            self.variable_var2 = 6

    def PopulateAqueous_var2(self):
        # Populate the combobox for variable 1 with the aqueous species names
        for i in range(len(self.species_concs_to_show.columns)):
            self.comboBox_var2_name.addItem(
                self.species_concs_to_show.columns[i])

    def PopulateMinerals_var2(self):
        # Populate the combobox for variable 1 with the mineral names
        for i in range(len(self.minerals_to_show.columns)):
            self.comboBox_var2_name.addItem(self.minerals_to_show.columns[i])

    def PopulateSolidSol_var2(self):
        # Populate the combobox for variable 1 with the solid solution names
        for i in range(len(self.solid_solutions_to_show.columns)):
            self.comboBox_var2_name.addItem(
                self.solid_solutions_to_show.columns[i])

    def PopulateElements_var2(self):
        # Populate the combobox for variable 1 with the solid solution names
        for i in range(len(self.elements_to_show.columns)):
            self.comboBox_var2_name.addItem(self.elements_to_show.columns[i])

    def GetVar2(self, name_arg):
        # Get the variable name to plot for variable 1
        self.name_var2_to_plot = self.comboBox_var2_name.itemText(name_arg)

    def selection_logzi(self, logzi_index):
        self.logzi_to_plot = None
        if self.comboBox_logzi.itemText(logzi_index) == 'Last':
            self.logzi_to_plot = -1
        elif self.comboBox_logzi.itemText(logzi_index) == '2nd to last':
            self.logzi_to_plot = -2
        elif self.comboBox_logzi.itemText(logzi_index) == '3rd to last':
            self.logzi_to_plot = -3
        elif self.comboBox_logzi.itemText(logzi_index) == '4th to last':
            self.logzi_to_plot = -4
        elif self.comboBox_logzi.itemText(logzi_index) == '5th to last':
            self.logzi_to_plot = -5
        elif self.comboBox_logzi.itemText(logzi_index) == '6th to last':
            self.logzi_to_plot = -6
        elif self.comboBox_logzi.itemText(logzi_index) == '7th to last':
            self.logzi_to_plot = -7
        elif self.comboBox_logzi.itemText(logzi_index) == '8th to last':
            self.logzi_to_plot = -8

    def set_xlim(self, state):
        """Reads the checkBox to know if x axis should start at a different location (self.xlim = 1), default: self.xlim = 0."""
        if state == Qt.Checked:
            self.xlim_value = 1
            self.lineEdit_xlim.setEnabled(True)
        else:
            self.xlim_value = 0
            self.lineEdit_xlim.setEnabled(False)

    def get_xlim(self):
        xlim_str = self.lineEdit_xlim.text()
        self.xlim = float(xlim_str)

    def species_selection_mode_2(self, logzi):

        # Isolate each fluid-rock ratio run in the dataframe to select the correct logzi for each F-R ratio
        self.minerals_to_show_mode2 = []
        self.solid_solutions_to_show_mode2 = []
        self.elements_to_show_mode2 = []
        self.species_concs_to_show_mode2 = []
        self.pH_to_show_mode2 = []
        self.fO2_to_show_mode2 = []
        for i in self.runs:
            # test = self.minerals_to_show[self.minerals_to_show['F-R ratio'] == i].iloc[0]
            self.minerals_to_show_mode2.append(
                self.minerals_to_show[self.minerals_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])
            self.solid_solutions_to_show_mode2.append(
                self.solid_solutions_to_show[self.solid_solutions_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])
            self.species_concs_to_show_mode2.append(
                self.species_concs_to_show[self.species_concs_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])
            self.elements_to_show_mode2.append(
                self.elements_to_show[self.elements_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])
            self.pH_to_show_mode2.append(
                self.pH_to_show[self.pH_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])
            self.fO2_to_show_mode2.append(
                self.fO2_to_show[self.fO2_to_show['F-R ratio'] == i].iloc[[0, self.logzi_to_plot]])

        # Concatenate the dataframes
        self.minerals_to_show_mode2 = pd.concat(
            self.minerals_to_show_mode2, ignore_index=True)
        self.solid_solutions_to_show_mode2 = pd.concat(
            self.solid_solutions_to_show_mode2, ignore_index=True)
        self.species_concs_to_show_mode2 = pd.concat(
            self.species_concs_to_show_mode2, ignore_index=True)
        self.elements_to_show_mode2 = pd.concat(
            self.elements_to_show_mode2, ignore_index=True)
        self.pH_to_show_mode2 = pd.concat(
            self.pH_to_show_mode2, ignore_index=True)
        self.fO2_to_show_mode2 = pd.concat(
            self.fO2_to_show_mode2, ignore_index=True)

        # Drop the first log zi
        to_drop = []
        for i in range(len(self.solid_solutions_to_show_mode2)):
            if i % 2 != 0:
                pass
            else:
                to_drop.append(i)
        self.minerals_to_show_mode2 = self.minerals_to_show_mode2.drop(to_drop)
        self.solid_solutions_to_show_mode2 = self.solid_solutions_to_show_mode2.drop(
            to_drop)
        self.species_concs_to_show_mode2 = self.species_concs_to_show_mode2.drop(
            to_drop)
        self.elements_to_show_mode2 = self.elements_to_show_mode2.drop(to_drop)
        self.pH_to_show_mode2 = self.pH_to_show_mode2.drop(to_drop)
        self.fO2_to_show_mode2 = self.fO2_to_show_mode2.drop(to_drop)

        # Display the window to select the species, minerals, elements, etc to plot.
        self.EQ6_species_Mode2 = EQ6_species_Mode2_Window(self.minerals_to_show_mode2, self.solid_solutions_to_show_mode2,
                                                          self.species_concs_to_show_mode2, self.elements_to_show_mode2,
                                                          self.pH_to_show_mode2, self.fO2_to_show_mode2)
        self.EQ6_species_Mode2.show()

    def Plot_EQ6(self):
        """ Generates the plot """

        # Single fluid-rock ratio plotting section
        if self.tabWidget.currentIndex() == 0:

            # Select which minerals, solid solutions and species to plot by looking at the checkboxes checked
            self.checked_minerals_list = []
            self.checked_species_conc_list = []
            try:
                self.checked_solid_sol_list = []
            except:
                pass
            self.checked_elements_list = []
            self.checked_items = []
            for i in range(self.gridLayout.count()):
                chBox = self.gridLayout.itemAt(i).widget()
                if not chBox.staticMetaObject.className() == 'QLabel':
                    if chBox.isChecked():
                        self.checked_items.append(chBox.text())

            # Get the items for each DataFrames
            for i in range(len(self.checked_items)):
                try:
                    if self.checked_items[i] in self.solid_solutions.columns:
                        self.checked_solid_sol_list.append(
                            self.checked_items[i])
                except:
                    pass
                if self.checked_items[i] in self.Mode_minerals.columns:
                    self.checked_minerals_list.append(self.checked_items[i])
                elif self.checked_items[i] in self.species_concs_show.columns:
                    self.checked_species_conc_list.append(
                        self.checked_items[i])
                elif self.checked_items[i] in self.elements.columns:
                    self.checked_elements_list.append(self.checked_items[i])

            # Plotting section
            fig1, ax = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
            for mi in self.checked_minerals_list:
                ax[0].plot(self.Mode_minerals['logzi'].iloc[1:],
                           self.Mode_minerals[mi].iloc[1:], '-o', lw=3, ms=2.5, label=mi)
            ax[0].legend()
            ax[0].set_ylabel('Minerals (vol%)')
            ax[0].set_title('Moles of mineral')
            ax[0].set_xlabel('Reaction progress (log zi)')
            # ax[0].set_ylim([-8,1])
            try:
                for mi in self.checked_solid_sol_list:
                    ax[1].plot(self.solid_solutions['log zi'].iloc[1:],
                               self.solid_solutions[mi].iloc[1:], '-o', lw=3, ms=2.5, label=mi)
                ax[1].legend()
                ax[1].set_ylabel('Molar proportion')
                ax[1].set_xlabel('Reaction progress (log zi)')
                ax[1].set_title('End-member proportions')
            except:
                ax[0].set_xlabel('Reaction progress (log zi)')
            fig1.tight_layout()

            fig2, axis = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
            for sp in self.checked_species_conc_list:
                axis[0].plot(self.species_concs_show['log zi'].iloc[1:],
                             self.species_concs_show[sp].iloc[1:], '-o', lw=3, ms=2.5, label=sp)
            axis[0].legend()
            axis[0].set_ylabel('Concentration (log moles)')
            axis[0].set_title('Concentration of aqueous species')
            for el in self.checked_elements_list:
                axis[1].plot(self.elements['Log zi'].iloc[1:],
                             self.elements[el].iloc[1:], '-o', lw=3, ms=2.5, label=el)
            axis[1].legend()
            axis[1].set_ylabel('Dissolved elements (mol/kg)')
            axis[1].set_xlabel('Log reaction progress (logzi)')
            fig2.tight_layout()

            fig3, axes = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
            axes[0].plot(self.logzi[1:], self.pH[1:], '-o', lw=3, ms=2.5)
            axes[0].set_ylabel('pH')
            axes[0].set_title('Concentration of aqueous species')
            axes[1].plot(self.logzi[1:], self.fO2[1:], '-o', lw=3, ms=2.5)
            axes[1].set_ylabel(r"$f_{O2}$")
            axes[1].set_xlabel('Log reaction progress (logzi)')
            fig3.tight_layout()

        # Fluid-rock comparison plotting section
        elif self.tabWidget.currentIndex() == 1:
            # Reads the .csv file to link run numbers and actual fluid-rock ratios
            self.df = pd.read_csv(
                self.path_folder_EQ6_outputs+'/List_F-R_ratios.csv')
            self.runs = self.df['Run #']
            self.FR_ratios = self.df['Fluid-rock ratios']

            # Drop the rows for the first reaction progress for all DataFrames
            self.species_concs_to_show = self.species_concs_to_show[
                self.species_concs_to_show['index'].values != -999.000000]
            self.minerals_to_show = self.minerals_to_show[self.minerals_to_show['log zi'] != -999.0]
            self.solid_solutions_to_show = self.solid_solutions_to_show[
                self.solid_solutions_to_show['log zi'] != -999.0]
            self.elements_to_show = self.elements_to_show[self.elements_to_show['Log zi'] != -999.0]
            self.pH_to_show = self.pH_to_show[self.pH_to_show['log zi'] != -999.0]
            self.fO2_to_show = self.fO2_to_show[self.fO2_to_show['log zi'] != -999.0]

            if self.plot_mode == 1:
                if self.nb_variables_to_plot == 1:

                    # Take the data for the variable to plot as a list of values
                    if self.variable_var1 == 1:
                        self.var_to_plot = self.species_concs_to_show[self.name_var1_to_plot]
                        self.logzi = self.species_concs_to_show['index']
                        self.FR_ratios = self.species_concs_to_show['F-R ratio']
                    elif self.variable_var1 == 2:
                        self.var_to_plot = self.minerals_to_show[self.name_var1_to_plot]
                        self.logzi = self.minerals_to_show['log zi']
                        self.FR_ratios = self.minerals_to_show['F-R ratio']
                    elif self.variable_var1 == 3:
                        self.var_to_plot = self.solid_solutions_to_show[self.name_var1_to_plot]
                        self.logzi = self.solid_solutions_to_show['log zi']
                        self.FR_ratios = self.solid_solutions_to_show['F-R ratio']
                    elif self.variable_var1 == 4:
                        self.var_to_plot = self.elements_to_show[self.name_var1_to_plot]
                        self.logzi = self.elements_to_show['Log zi']
                        self.FR_ratios = self.elements_to_show['F-R ratio']
                    elif self.variable_var1 == 5:
                        self.var_to_plot = self.pH_to_show['pH']
                        self.logzi = self.pH_to_show['log zi']
                        self.FR_ratios = self.pH_to_show['F-R ratio']
                    elif self.variable_var1 == 6:
                        self.var_to_plot = self.fO2_to_show['fO2']
                        self.logzi = self.fO2_to_show['log zi']
                        self.FR_ratios = self.fO2_to_show['F-R ratio']

                    # Plotting section
                    fig = plt.figure()
                    ax = plt.axes(projection='3d')
                    surf = ax.plot_trisurf(
                        self.logzi, self.FR_ratios, self.var_to_plot, label=self.name_var1_to_plot)
                    surf._edgecolors2d = surf._edgecolor3d
                    surf._facecolors2d = surf._facecolor3d
                    # ax.set_zlim(-5, 0)
                    if self.xlim_value == 1:
                        ax.set_xlim([self.xlim, np.max(self.logzi)])
                    ax.legend()
                    ax.set_title('Surface plot')
                    ax.set_xlabel("log zi")
                    ax.set_ylabel("Fluid-rock ratio")
                    # ax.set_zlabel("log mole conc")

                elif self.nb_variables_to_plot == 2:
                    if self.variable_var1 == 1:
                        self.var1_to_plot = self.species_concs_to_show[self.name_var1_to_plot]
                        self.logzi = self.species_concs_to_show['index']
                        self.FR_ratios = self.species_concs_to_show['F-R ratio']
                    elif self.variable_var1 == 2:
                        self.var1_to_plot = self.minerals_to_show[self.name_var1_to_plot]
                        self.logzi = self.minerals_to_show['log zi']
                        self.FR_ratios = self.minerals_to_show['F-R ratio']
                    elif self.variable_var1 == 3:
                        self.var1_to_plot = self.solid_solutions_to_show[self.name_var1_to_plot]
                        self.logzi = self.solid_solutions_to_show['log zi']
                        self.FR_ratios = self.solid_solutions_to_show['F-R ratio']
                    elif self.variable_var1 == 4:
                        self.var1_to_plot = self.elements_to_show[self.name_var1_to_plot]
                        self.logzi = self.elements_to_show['Log zi']
                        self.FR_ratios = self.elements_to_show['F-R ratio']
                    elif self.variable_var1 == 5:
                        self.var1_to_plot = self.pH_to_show['pH']
                        self.logzi = self.pH_to_show['log zi']
                        self.FR_ratios = self.pH_to_show['F-R ratio']
                    elif self.variable_var1 == 6:
                        self.var1_to_plot = self.fO2_to_show['fO2']
                        self.logzi = self.fO2_to_show['log zi']
                        self.FR_ratios = self.fO2_to_show['F-R ratio']

                    if self.variable_var2 == 1:
                        self.var2_to_plot = self.species_concs_to_show[self.name_var2_to_plot]
                        self.logzi = self.species_concs_to_show['index']
                        self.FR_ratios = self.species_concs_to_show['F-R ratio']
                    elif self.variable_var2 == 2:
                        self.var2_to_plot = self.minerals_to_show[self.name_var2_to_plot]
                        self.logzi = self.minerals_to_show['log zi']
                        self.FR_ratios = self.minerals_to_show['F-R ratio']
                    elif self.variable_var2 == 3:
                        self.var2_to_plot = self.solid_solutions_to_show[self.name_var2_to_plot]
                        self.logzi = self.solid_solutions_to_show['log zi']
                        self.FR_ratios = self.solid_solutions_to_show['F-R ratio']
                    elif self.variable_var2 == 4:
                        self.var2_to_plot = self.elements_to_show[self.name_var2_to_plot]
                        self.logzi = self.elements_to_show['Log zi']
                        self.FR_ratios = self.elements_to_show['F-R ratio']
                    elif self.variable_var2 == 5:
                        self.var2_to_plot = self.pH_to_show['pH']
                        self.logzi = self.pH_to_show['log zi']
                        self.FR_ratios = self.pH_to_show['F-R ratio']
                    elif self.variable_var2 == 6:
                        self.var2_to_plot = self.fO2_to_show['fO2']
                        self.logzi = self.fO2_to_show['log zi']
                        self.FR_ratios = self.fO2_to_show['F-R ratio']

                    # Plotting section
                    fig = plt.figure()
                    ax = plt.axes(projection='3d')
                    surf1 = ax.plot_trisurf(
                        self.logzi, self.FR_ratios, self.var1_to_plot, label=self.name_var1_to_plot)
                    surf2 = ax.plot_trisurf(
                        self.logzi, self.FR_ratios, self.var2_to_plot, label=self.name_var2_to_plot)
                    surf1._edgecolors2d = surf1._edgecolor3d
                    surf1._facecolors2d = surf1._facecolor3d
                    surf2._edgecolors2d = surf2._edgecolor3d
                    surf2._facecolors2d = surf2._facecolor3d
                    if self.xlim_value == 1:
                        ax.set_xlim([self.xlim, np.max(self.logzi)])
                    ax.set_title('Surface plot')
                    ax.set_xlabel("log zi")
                    ax.set_ylabel("Fluid-rock ratio")
                    ax.legend()
                    # ax.set_zlabel("log mole conc")

            elif self.plot_mode == 2:
                # Select which minerals, solid solutions and species to plot by looking at the checkboxes checked for Mode 2
                self.checked_minerals_list = []
                self.checked_species_conc_list = []
                if not self.minerals_to_show_mode2.empty:
                    self.checked_solid_sol_list = []
                self.checked_elements_list = []
                self.checked_items = []
                for i in range(self.EQ6_species_Mode2.gridLayout_mode2.count()):
                    chBox = self.EQ6_species_Mode2.gridLayout_mode2.itemAt(
                        i).widget()
                    if not chBox.staticMetaObject.className() == 'QLabel':
                        if chBox.isChecked():
                            self.checked_items.append(chBox.text())

                # Get the items for each DataFrames
                for i in range(len(self.checked_items)):
                    if not self.solid_solutions_to_show_mode2.empty:
                        if self.checked_items[i] in self.solid_solutions_to_show_mode2.columns:
                            self.checked_solid_sol_list.append(
                                self.checked_items[i])
                    if self.checked_items[i] in self.minerals_to_show_mode2.columns:
                        self.checked_minerals_list.append(
                            self.checked_items[i])
                    elif self.checked_items[i] in self.species_concs_to_show_mode2.columns:
                        self.checked_species_conc_list.append(
                            self.checked_items[i])
                    elif self.checked_items[i] in self.elements_to_show_mode2.columns:
                        self.checked_elements_list.append(
                            self.checked_items[i])

                # Plotting section for Mode 2
                fig1, ax = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
                for mi in self.checked_minerals_list:
                    ax[0].plot(self.FR_ratios,
                               self.minerals_to_show_mode2[mi], label=mi)
                ax[0].legend()
                ax[0].set_ylabel('Minerals (vol%)')
                ax[0].set_title('Moles of mineral')
                for mi in self.checked_solid_sol_list:
                    ax[1].plot(
                        self.FR_ratios, self.solid_solutions_to_show_mode2[mi], label=mi)
                ax[1].legend()
                ax[1].set_ylabel('Molar proportion')
                ax[1].set_xlabel('Fluid-rock ratio')
                ax[1].set_title('End-member proportions')
                fig1.tight_layout()

                fig2, axis = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
                for sp in self.checked_species_conc_list:
                    axis[0].plot(
                        self.FR_ratios, self.species_concs_to_show_mode2[sp], label=sp)
                axis[0].legend()
                axis[0].set_ylabel('Concentration (log moles)')
                axis[0].set_title('Concentration of aqueous species')
                for el in self.checked_elements_list:
                    axis[1].plot(self.FR_ratios,
                                 self.elements_to_show_mode2[el], label=el)
                axis[1].legend()
                axis[1].set_ylabel('Dissolved elements (mol/kg)')
                axis[1].set_xlabel('Fluid-rock ratio')
                fig2.tight_layout()

                fig3, axes = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
                axes[0].plot(self.FR_ratios,
                             self.pH_to_show_mode2['pH'], '-o', lw=3, ms=2.5)
                axes[0].set_ylabel('pH')
                axes[1].plot(self.FR_ratios,
                             self.fO2_to_show_mode2['fO2'], '-o', lw=3, ms=2.5)
                axes[1].set_ylabel(r"$f_{O2}$")
                axes[1].set_xlabel('Fluid-rock ratio')
                fig3.tight_layout()

        # Ternary plot
        if self.tabWidget.currentIndex() == 2:

            # Take the data for the variable to plot as a list of values
            if self.variable == 1:
                self.to_plot = self.species_concs_to_show[[
                    self.var_to_plot, 'Run #']]
            elif self.variable == 2:
                self.to_plot = self.minerals_to_show[[
                    self.var_to_plot, 'Run #']]
            elif self.variable == 3:
                self.SolidS_show = self.solid_solutions_to_show.copy()
                self.SolidS_show = self.SolidS_show.fillna(0)
                self.to_plot = self.SolidS_show[[
                    self.var_to_plot, 'Run #']]
            elif self.variable == 4:
                self.to_plot = self.pH_to_show[['pH', 'Run #']]
            elif self.variable == 5:
                self.to_plot = self.fO2_to_show[['fO2', 'Run #']]
            elif self.variable == 6:
                self.to_plot = self.elements_to_show[[
                    self.var_to_plot, 'Run #']]
            elif self.variable == 7:
                self.to_plot = self.Mass_solvent_to_show[['mass solvent (kg)', 'Run #']]
            elif self.variable == 8:
                self.IsotopicData_to_show = self.IsotopicData_to_show.fillna(0)
                self.to_plot = self.IsotopicData_to_show[[
                    self.var_to_plot, 'Run #']]

            # Create the values to plot
            # Reads the .csv file to link run numbers and actual ternary proportions
            self.df = pd.read_csv(
                self.path_folder_EQ6_outputs+'/List_proportions.csv')
            self.runs = self.df['Run #']
            self.val_to_plot = []
            for i in range(len(self.runs)):
                self.run = self.to_plot.loc[self.to_plot['Run #'].values ==
                                            self.runs.iloc[i]]
                if self.variable == 1:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            10 ** (self.run[self.var_to_plot].iloc[self.logzi_to_plot]))
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            10 ** (self.run[self.var_to_plot].iloc[self.logzi_to_plot])-10 ** (self.run[self.var_to_plot].iloc[0]))
                elif self.variable == 2:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            self.run[self.var_to_plot].iloc[self.logzi_to_plot])
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            self.run[self.var_to_plot].iloc[self.logzi_to_plot]-self.run[self.var_to_plot].iloc[0])
                elif self.variable == 3:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(float(
                            self.run[self.var_to_plot].iloc[self.logzi_to_plot]))
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            self.run[self.var_to_plot].iloc[self.logzi_to_plot]-self.run[self.var_to_plot].iloc[0])
                elif self.variable == 4:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            self.run['pH'].iloc[self.logzi_to_plot])
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            self.run['pH'].iloc[self.logzi_to_plot]-self.run['pH'].iloc[0])
                elif self.variable == 5:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            self.run['fO2'].iloc[self.logzi_to_plot])
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            self.run['fO2'].iloc[self.logzi_to_plot]-self.run['fO2'].iloc[0])
                elif self.variable == 6:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            10 ** (self.run[self.var_to_plot].iloc[self.logzi_to_plot]))
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            10 ** (self.run[self.var_to_plot].iloc[self.logzi_to_plot])-10 ** (self.run[self.var_to_plot].iloc[0]))
                elif self.variable == 7:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            self.run['mass solvent (kg)'].iloc[self.logzi_to_plot])
                    elif self.setDiffValueParam == 1:
                        self.val_to_plot.append(
                            self.run['mass solvent (kg)'].iloc[self.logzi_to_plot]-self.run['mass solvent (kg)'].iloc[0])
                if self.variable == 8:
                    if self.setDiffValueParam == 0:
                        self.val_to_plot.append(
                            self.run[self.var_to_plot].iloc[self.logzi_to_plot])

            # Boundary and Gridlines
            scale = 100
            figure, tax = ternary.figure(scale=scale)

            # Draw Boundary and Gridlines
            tax.boundary(linewidth=2.0)
            tax.gridlines(color="black", multiple=5)

            # Set Axis labels and Title
            fontsize = 12
            tax.right_corner_label(self.name_A, fontsize=fontsize)
            tax.top_corner_label(self.name_B, fontsize=fontsize)
            tax.left_corner_label(self.name_C, fontsize=fontsize)

            # Set ticks
            tax.ticks(axis='lbr', multiple=10, linewidth=1, offset=0.025)
            tax.get_axes().axis('off')

            # Plots points
            if self.variable == 3:
                # Get the true minimum of the variable to plot
                val = self.val_to_plot.copy()
                val.sort()
                val=list(set(val))
                # if len(val) == 0:
                #     min_val = val[0]
                # else:
                min_val = val[0] if val[0]!=0 else val[1]

                self.masked_data = np.ma.masked_equal(self.val_to_plot, 0) # Mask values at 0
                cmap = plt.cm.viridis
                cmap.set_bad(alpha=0)  # Make masked values transparent
                if self.setMaxValueParam == 1:
                    tax.scatter(self.points, vmin=min_val, vmax=self.MaxValueTernary,
                                colormap=plt.cm.viridis, colorbar=True, c=self.masked_data, cmap=cmap)
                else:
                    tax.scatter(self.points, vmin=min_val, vmax=max(self.val_to_plot),
                                colormap=plt.cm.viridis, colorbar=True, c=self.masked_data, cmap=cmap)
            else:
                if self.setMaxValueParam == 1:
                    tax.scatter(self.points, vmin=min(self.val_to_plot), vmax=self.MaxValueTernary,
                                colormap=plt.cm.viridis, colorbar=True, c=self.val_to_plot, cmap=plt.cm.viridis)
                else:
                    tax.scatter(self.points, vmin=min(self.val_to_plot), vmax=max(self.val_to_plot),
                                colormap=plt.cm.viridis, colorbar=True, c=self.val_to_plot, cmap=plt.cm.viridis)
            if self.variable == 1:
                if self.setDiffValueParam == 0:
                    plt.text(-25, 90, self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'concentration (mol/kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(-25, 90, 'Change' + self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'concentration (mol/kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change ' + self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_change_plot.csv', index=False)
            elif self.variable == 2:
                if self.setDiffValueParam == 0:
                    plt.text(-25, 90, self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'mode (vol%)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(-25, 90, 'Change' + self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'mode (vol%)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change ' + self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_change_plot.csv', index=False)
            elif self.variable == 3:
                if self.setDiffValueParam == 0:
                    plt.text(-25, 90, self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'proportion (%)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(-25, 90, 'Change' + self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'proportion (%)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change ' + self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_change_plot.csv', index=False)
            elif self.variable == 4:
                if self.setDiffValueParam == 0:
                    plt.text(0, 85, 'pH', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'pH' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/pH_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(0, 85, 'Change pH', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change pH' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/pH_change_plot.csv', index=False)
            elif self.variable == 5:
                if self.setDiffValueParam == 0:
                    plt.text(0, 85, r"log $f_{O_2}$", fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'log fO2' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/LogfO2_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(0, 85, r"Change log $f_{O_2}$", fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change log fO2' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/LogfO2_change_plot.csv', index=False)
            elif self.variable == 6:
                if self.setDiffValueParam == 0:
                    plt.text(-25, 90, 'Dissolved ' + self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'concentration (mol/kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(-25, 90, 'Change dissolved ' + self.var_to_plot, fontsize=fontsize)
                    plt.text(-25, 85, 'concentration (mol/kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Change ' + self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_change_plot.csv', index=False)
            elif self.variable == 7:
                if self.setDiffValueParam == 0:
                    plt.text(-10, 85, 'Mass solvent (kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Mass solvent (kg)' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/Mass_solvent_plot.csv', index=False)
                elif self.setDiffValueParam == 1:
                    plt.text(-20, 85, 'Mass solvent change (kg)', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, 'Mass solvent change (kg)' : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/Mass_solvent_change_plot.csv', index=False)
            elif self.variable == 8:
                if self.setDiffValueParam == 0:
                    plt.text(-25, 90, u'$\delta ^{13}C$ ' + self.var_to_plot + ' $(‰)$', fontsize=fontsize)
                    self.SavePlotValues = pd.DataFrame({'Run #' : self.runs, self.var_to_plot : self.val_to_plot})
                    self.SavePlotValues.to_csv(self.path_folder_EQ6_outputs + '/'+self.var_to_plot+'_plot.csv', index=False)

            # Remove default Matplotlib Axes
            tax.clear_matplotlib_ticks()

        # Isotopes plotting section
        if self.tabWidget.currentIndex() == 3:

            # Take the data for the variable to plot as a list of values
            self.to_plot = self.isotopes[[
                self.var_to_plot, 'Run #']]

            # Create the values to plot
            # Reads the .csv file to link run numbers and actual ternary proportions
            self.df = pd.read_csv(
                self.path_folder_EQ6_outputs+'/List_proportions.csv')
            self.runs = self.df['Run #']
            self.val_to_plot = []
            for i in range(len(self.runs)):
                self.run = self.to_plot.loc[self.to_plot['Run #'].values ==
                                            self.runs.iloc[i]]
                self.val_to_plot.append(
                    self.run[self.var_to_plot].iloc[self.logzi_to_plot])

            # Boundary and Gridlines
            scale = 100
            figure, tax = ternary.figure(scale=scale)

            # Draw Boundary and Gridlines
            tax.boundary(linewidth=2.0)
            tax.gridlines(color="black", multiple=5)

            # Set Axis labels and Title
            fontsize = 12
            tax.right_corner_label(self.name_A, fontsize=fontsize)
            tax.top_corner_label(self.name_B, fontsize=fontsize)
            tax.left_corner_label(self.name_C, fontsize=fontsize)

            # Set ticks
            tax.ticks(axis='lbr', multiple=10, linewidth=1, offset=0.025)
            tax.get_axes().axis('off')

            # Plots points
            tax.scatter(self.points, vmin=min(self.val_to_plot), vmax=max(self.val_to_plot),
                        colormap=plt.cm.viridis, colorbar=True, c=self.val_to_plot, cmap=plt.cm.viridis)
            # tax.scatter(self.points, vmax=0.01, colormap=plt.cm.viridis, colorbar=True, c=self.val_to_plot, cmap=plt.cm.viridis)
            plt.text(-25, 90, u'$\delta ^{13}C$ $(‰)$', fontsize=fontsize)
            plt.text(-25, 85, self.var_to_plot, fontsize=fontsize)

        # Show the window with the plot
        if self.tabWidget.currentIndex() <= 1:
            plt.show()
        elif self.tabWidget.currentIndex() >= 2:
            ternary.plt.show()

    def animation(self):
        """ Create and plot an animation of the last 10 logzi using the variable selcted in the ternary tab"""

        # Take the data for the variable to plot as a list of values
        if self.variable == 1:
            self.to_plot = self.species_concs_to_show[[
                self.var_to_plot, 'Run #']]
        elif self.variable == 2:
            self.to_plot = self.minerals_to_show[[self.var_to_plot, 'Run #']]
        elif self.variable == 3:
            self.to_plot = self.solid_solutions_to_show[[
                self.var_to_plot, 'Run #']]
        elif self.variable == 4:
            self.to_plot = self.pH_to_show[['pH', 'Run #']]
        elif self.variable == 5:
            self.to_plot = self.fO2_to_show[['fO2', 'Run #']]
        elif self.variable == 6:
            self.to_plot = self.elements_to_show[[
                self.var_to_plot, 'Run #']]
        self.max_to_plot = np.max(self.to_plot[self.var_to_plot])

        for j in range(-10, 0):

            # Create the values to plot
            # Reads the .csv file to link run numbers and actual fluid-rock ratios
            self.df = pd.read_csv(
                self.path_folder_EQ6_outputs+'/List_proportions.csv')
            self.runs = self.df['Run #']
            self.val_to_plot = []
            for i in range(len(self.runs)):
                self.run = self.to_plot.loc[self.to_plot['Run #'].values ==
                                            self.runs.iloc[i]]
                if self.variable == 1:
                    self.val_to_plot.append(
                        10 ** (self.run[self.var_to_plot].iloc[j]))
                elif self.variable == 2:
                    self.val_to_plot.append(self.run[self.var_to_plot].iloc[j])
                elif self.variable == 3:
                    self.val_to_plot.append(self.run[self.var_to_plot].iloc[j])
                elif self.variable == 4:
                    self.val_to_plot.append(self.run['pH'].iloc[j])
                elif self.variable == 5:
                    self.val_to_plot.append(10 ** (self.run['fO2'].iloc[j]))
                elif self.variable == 1:
                    self.val_to_plot.append(
                        10 ** (self.run[self.var_to_plot].iloc[j]))

            # Boundary and Gridlines
            scale = 100
            figure, tax = ternary.figure(scale=scale)

            # Draw Boundary and Gridlines
            tax.boundary(linewidth=2.0)
            tax.gridlines(color="black", multiple=5)

            # Set Axis labels and Title
            fontsize = 12
            tax.right_corner_label(self.name_A, fontsize=fontsize)
            tax.top_corner_label(self.name_B, fontsize=fontsize)
            tax.left_corner_label(self.name_C, fontsize=fontsize)
            # tax.right_corner_label('Cpx', fontsize=fontsize)
            # tax.top_corner_label('Ol', fontsize=fontsize)
            # tax.left_corner_label('Opx  ', fontsize=fontsize)

            # Set ticks
            tax.ticks(axis='lbr', multiple=10, linewidth=1, offset=0.025)
            tax.get_axes().axis('off')

            # Plots points
            tax.scatter(self.points, vmax=self.max_to_plot, colormap=plt.cm.viridis,
                        colorbar=True, c=self.val_to_plot, cmap=plt.cm.viridis)
            tax.set_title(self.var_to_plot +
                          ' mode (vol%)\n\n', fontsize=fontsize)

            # Remove default Matplotlib Axes
            tax.clear_matplotlib_ticks()

            # Show the window with the plot
            figure.savefig(self.path_folder_EQ6_outputs +
                           '/Ternary_' + self.var_to_plot + '_' + str(j) + '.png')

        plt.close()
        fig = plt.figure()
        img = []
        for j in range(-10, 0):
            img.append(self.path_folder_EQ6_outputs + 'Ternary_' + self.var_to_plot + '_' + str(j) + '.png')  # some array of images
        for i in range(len(img)):
            ims = plt.imread(img[i])
        frames = []  # for storing the generated images
        for i in range(len(img)):
            ims = plt.imread(img[i])
            frames.append([plt.imshow(ims, animated=True)])

        ani = animation.ArtistAnimation(fig, frames, interval=1000, blit=True,
                                        repeat_delay=1000)

        ani.save(self.path_folder_EQ6_outputs + 'Ternary.mp4')
        # plt.close()
        plt.show()


class Auto_EQ36_App(QMainWindow, EQ36_Automate_Layout.Ui_MainWindow):

    def __init__(self):
        super(self.__class__, self).__init__()
        self.setupUi(self)

        # Define variables
        self.nb_ratios = None
        self.current_ratio = None
        self.high_ratio = None
        self.path_folder_FR_EQ3 = None
        self.path_folder_FR_EQ6 = None
        self.path_folder_ternary_EQ3 = None
        self.path_folder_ternary_EQ6 = None
        self.resolution = 1
        self.RunEq3Value = 0
        self.SpecialReactantsValue = 0
        self.setNumberMineralIso = 1

        self.home()

    def home(self):
        """ Connect the GUI to the different functions """
        self.actionQuit.triggered.connect(self.close_application)
        self.actionEQ6_Figure.triggered.connect(self.EQ6_species)

        # Signals for fluid-rock ratios tab
        self.pushButton_FR_folder_EQ3.clicked.connect(self.folder_browse_FR_EQ3)
        self.pushButton_FR_folder_EQ6.clicked.connect(self.folder_browse_FR_EQ6)
        self.pushButton_FR_run.clicked.connect(self.Run_FR)
        self.lineEdit_FR_current_ratio.editingFinished.connect(self.def_initial_ratio_FR)
        self.lineEdit_FR_high_ratio.editingFinished.connect(self.def_high_ratio_FR)
        self.lineEdit_FR_nb_ratios.editingFinished.connect(self.def_nb_ratios_FR)

        # Signals for ternary tab
        self.pushButton_ternary_folder_EQ3.clicked.connect(self.folder_browse_ter_EQ3)
        self.pushButton_ternary_folder_EQ6.clicked.connect(self.folder_browse_ter_EQ6)
        self.comboBox_min1_name.activated.connect(self.def_min1_ter)
        self.comboBox_min2_name.activated.connect(self.def_min2_ter)
        self.comboBox_min3_name.activated.connect(self.def_min3_ter)
        self.lineEdit_ternary_FR.editingFinished.connect(self.def_ternary_ratio_FR)
        self.comboBox_resolution_ter.activated.connect(self.def_resolution_ter)
        self.pushButton_ternary_run.clicked.connect(self.Run_ter)
        self.checkBox_SpecialReactant.stateChanged.connect(self.setSpecialReactants)
        self.checkBox_RunEQ3.stateChanged.connect(self.setRunEQ3)

        # Signals for isotopic tab
        self.pushButton_Isotopic_folder_EQ6.clicked.connect(self.folder_browse_Iso_EQ6)
        self.comboBox_nb_minerals.activated.connect(self.DefineNumberMinerals)
        self.lineEdit_d13C_fluid.editingFinished.connect(self.DefineIsoFluid)
        self.comboBox_nb_min1.activated.connect(self.DefineNameMineral1)
        self.lineEdit_d13C_min1.editingFinished.connect(self.DefineIsoMineral1)
        self.comboBox_nb_min2.activated.connect(self.DefineNameMineral2)
        self.lineEdit_d13C_min2.editingFinished.connect(self.DefineIsoMineral2)
        self.lineEdit_temperature.editingFinished.connect(self.DefineTemperature)
        self.pushButton_Isotopic_run.clicked.connect(self.Run_Iso)

    def close_application(self):
        """ Display a message if the user click "Quit Auto_EQ36 to make sure the user wants to quit the application" """
        choice = QMessageBox.question(self, 'Quit!?',
                                      "Do you really want to quit the application? Any unsaved changes will be lost.",
                                      QMessageBox.Yes | QMessageBox.No)
        if choice == QMessageBox.Yes:
            sys.exit()
        else:
            pass

    def folder_browse_FR_EQ3(self):
        # Get the path for the EQ3 folder for fluid-rock ratios mode
        self.path_folder_FR_EQ3 = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ3 files", "Desktop")  # Path for EQ3 folder for fluid/rock ratio batches

    def folder_browse_FR_EQ6(self):
        # Get the path for the EQ6 folder for fluid-rock ratios mode
        self.path_folder_FR_EQ6 = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ6 files", "Desktop")  # Path for EQ6 folder for fluid/rock ratio batches

    def folder_browse_ter_EQ3(self):
        # Get the path for the EQ3 folder for ternary mode
        self.path_folder_ternary_EQ3 = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ3 files", "Desktop")  # Path for EQ3 folder for ternary composition batches

    def folder_browse_ter_EQ6(self):
        # Get the path for the EQ6 folder for ternary mode
        self.path_folder_ternary_EQ6 = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ6 files", "Desktop")  # Path for EQ6 folder for ternary composition batches

        # Get the name of the minerals from the input fil to populate the comboboxes
        input_eq6 = open(self.path_folder_ternary_EQ6 + '/input', 'r')
        mineral_names = []
        for num, line in enumerate(input_eq6, 1):
            if 'reactant=' in line:
                mineral_names.append(line.split(' ')[3].strip('\n'))

        # Populate the comboboxes with the minerals names
        for i in range(len(mineral_names)):
            self.comboBox_min1_name.addItem(mineral_names[i])
            self.comboBox_min2_name.addItem(mineral_names[i])
            self.comboBox_min3_name.addItem(mineral_names[i])
    
    def folder_browse_Iso_EQ6(self):
        # Get the path for the EQ6 folder for isotopic mode
        self.path_folder_Isotopic_EQ6 = QFileDialog.getExistingDirectory(
            self, "Select the folder with EQ6 csv files", "Desktop")  # Path for EQ6 folder for ternary composition batches

    def def_initial_ratio_FR(self):
        current_ratio_str = self.lineEdit_FR_current_ratio.text()
        self.current_ratio = float(current_ratio_str)

    def def_high_ratio_FR(self):
        high_ratio_str = self.lineEdit_FR_high_ratio.text()
        self.high_ratio = float(high_ratio_str)

    def def_nb_ratios_FR(self):
        nb_ratios_str = self.lineEdit_FR_nb_ratios.text()
        self.nb_ratios = int(nb_ratios_str)

    def def_min1_ter(self, name1_arg):
        self.min1 = None
        self.min1 = self.comboBox_min1_name.itemText(name1_arg)

    def def_min2_ter(self, name2_arg):
        self.min2 = None
        self.min2 = self.comboBox_min2_name.itemText(name2_arg)

    def def_min3_ter(self, name3_arg):
        self.min3 = None
        self.min3 = self.comboBox_min3_name.itemText(name3_arg)

    def def_ternary_ratio_FR(self):
        ter_ratio_str = self.lineEdit_ternary_FR.text()
        self.ter_FR_ratio = float(ter_ratio_str)

    def def_resolution_ter(self, res_index):
        # self.resolution = None
        if self.comboBox_resolution_ter.itemText(res_index) == 'Resolution 1 (10%)':
            self.resolution = 1
        elif self.comboBox_resolution_ter.itemText(res_index) == 'Resolution 2 (5%)':
            self.resolution = 2
        elif self.comboBox_resolution_ter.itemText(res_index) == 'Resolution 3 (2.5%)':
            self.resolution = 3
        elif self.comboBox_resolution_ter.itemText(res_index) == 'Resolution 4 (1%)':
            self.resolution = 4

    def setSpecialReactants(self, state):
        """Reads the checkBox to know if there are special reactants in the EQ6 input file."""
        if state == Qt.Checked:
            self.SpecialReactantsValue = 1
        else:
            self.SpecialReactantsValue = 0

    def setRunEQ3(self, state):
        """Reads the checkBox to know if the user wants to run EQ3 before EQ6."""
        if state == Qt.Checked:
            self.RunEq3Value = 1
        else:
            self.RunEq3Value = 0

    def Run_FR(self):
        """ Launch the script that automatize the batch run of EQ3-6 with different fluid/rock ratios """
        Auto_FR_EQ36.Run_batches(self.path_folder_FR_EQ3, self.path_folder_FR_EQ6,
                                 self.nb_ratios, self.current_ratio, self.high_ratio)

    def Run_ter(self):
        """ Launch the script that automatize the batch run of EQ3-6 with different ternary compositions """

        # Assemble the mineral names into a list
        self.minerals_ter = [self.min1, self.min2, self.min3]

        # Execute the computation
        if self.SpecialReactantsValue == 0:
            if self.RunEq3Value == 0:
                Auto_ter_EQ36.Run_batches(self.path_folder_ternary_EQ3, self.path_folder_ternary_EQ6,
                                    self.resolution, self.ter_FR_ratio, self.minerals_ter)
            elif self.RunEq3Value == 1:
                Auto_ter_EQ36_noEQ3.Run_batches(self.path_folder_ternary_EQ6,
                                    self.resolution, self.ter_FR_ratio, self.minerals_ter)

        elif self.SpecialReactantsValue == 1:
            if self.RunEq3Value == 0:
                Auto_ter_EQ36_Special_reactant.Run_batches(self.path_folder_ternary_EQ3, self.path_folder_ternary_EQ6,
                                    self.resolution, self.ter_FR_ratio, self.minerals_ter)
            elif self.RunEq3Value == 1:
                Auto_ter_EQ36_Special_reactant_noEQ3.Run_batches(self.path_folder_ternary_EQ6,
                                    self.resolution, self.ter_FR_ratio, self.minerals_ter)

    def DefineNumberMinerals(self, min_index):
        """ Get from the user the number of C reactants minerals in the protolith """
        if self.comboBox_nb_minerals.itemText(min_index) == '0 mineral':
            self.comboBox_nb_min1.setEnabled(False)
            self.lineEdit_d13C_min1.setEnabled(False)
            self.label_name_min1.setEnabled(False)
            self.label_d13C_min1.setEnabled(False)
            self.comboBox_nb_min2.setEnabled(False)
            self.lineEdit_d13C_min2.setEnabled(False)
            self.label_name_min2.setEnabled(False)
            self.label_d13C_min2.setEnabled(False)
            self.setNumberMineralIso = 1
        elif self.comboBox_nb_minerals.itemText(min_index) == '1 mineral':
            self.comboBox_nb_min1.setEnabled(True)
            self.lineEdit_d13C_min1.setEnabled(True)
            self.label_name_min1.setEnabled(True)
            self.label_d13C_min1.setEnabled(True)
            self.comboBox_nb_min2.setEnabled(False)
            self.lineEdit_d13C_min2.setEnabled(False)
            self.label_name_min2.setEnabled(False)
            self.label_d13C_min2.setEnabled(False)
            self.setNumberMineralIso = 1
        elif self.comboBox_nb_minerals.itemText(min_index) == '2 minerals':
            self.comboBox_nb_min1.setEnabled(True)
            self.lineEdit_d13C_min1.setEnabled(True)
            self.label_name_min1.setEnabled(True)
            self.label_d13C_min1.setEnabled(True)
            self.comboBox_nb_min2.setEnabled(True)
            self.lineEdit_d13C_min2.setEnabled(True)
            self.label_name_min2.setEnabled(True)
            self.label_d13C_min2.setEnabled(True)
            self.setNumberMineralIso = 2

    def DefineIsoFluid(self):
        """ Get from the user the d13C signature of the EQ3 fluid """
        self.FluidIsoComp = self.lineEdit_d13C_fluid.text()

    def DefineNameMineral1(self, min_index):
        """ Get from the user the name of mineral 1 """
        if self.comboBox_nb_min1.itemText(min_index) == 'Calcite(SS)':
            self.Min1NameIso = 'CALCITE(SS)'
        elif self.comboBox_nb_min1.itemText(min_index) == 'Dolomite':
            self.Min1NameIso = 'DOLOMITE'
        elif self.comboBox_nb_min1.itemText(min_index) == 'Graphite':
            self.Min1NameIso = 'GRAPHITE'
        elif self.comboBox_nb_min1.itemText(min_index) == 'Diamond':
            self.Min1NameIso = 'DIAMOND'
        elif self.comboBox_nb_min1.itemText(min_index) == 'Aragonite':
            self.Min1NameIso = 'ARAGONITE'

    def DefineIsoMineral1(self):
        """ Get from the user the d13C signature of mineral 1 """
        self.Min1IsoComp = self.lineEdit_d13C_min1.text()

    def DefineNameMineral2(self, min_index):
        """ Get from the user the name of mineral 2 """
        if self.comboBox_nb_min2.itemText(min_index) == 'Calcite(SS)':
            self.Min2NameIso = 'CALCITE(SS)'
        elif self.comboBox_nb_min2.itemText(min_index) == 'Dolomite':
            self.Min2NameIso = 'DOLOMITE'
        elif self.comboBox_nb_min2.itemText(min_index) == 'Graphite':
            self.Min2NameIso = 'GRAPHITE'
        elif self.comboBox_nb_min2.itemText(min_index) == 'Diamond':
            self.Min2NameIso = 'DIAMOND'
        elif self.comboBox_nb_min2.itemText(min_index) == 'Aragonite':
            self.Min2NameIso = 'ARAGONITE'

    def DefineIsoMineral2(self):
        """ Get from the user the d13C signature of mineral 2 """
        self.Min2IsoComp = self.lineEdit_d13C_min2.text()

    def DefineTemperature(self):
        """ Get from the user the temperature in Celsius """
        self.TempIso = self.lineEdit_temperature.text()

    def Run_Iso(self):
        """ Compute the isotopic composition of fluid and minerals """

        # Load the Aqueous species csv file to se if CH4 or CO2 are present and set the reference species
        SpeciesAq = pd.read_csv(self.path_folder_Isotopic_EQ6 + '/Aqueous_species_conc.csv')
        if 'CH4(AQ)' in SpeciesAq.columns:
            if self.setNumberMineralIso == 0:
                Auto_iso_EQ36_CH4.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp], self.TempIso)
            elif self.setNumberMineralIso == 1:
                # Auto_iso_EQ36_CH4.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp,self.Min1IsoComp], self.TempIso)
                Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, 
                [float(self.FluidIsoComp),(self.Min1NameIso,float(self.Min1IsoComp))], float(self.TempIso))
            elif self.setNumberMineralIso == 2:
                # Auto_iso_EQ36_CH4.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp, self.Min1IsoComp, self.Min2IsoComp], self.TempIso)
                Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, 
                [float(self.FluidIsoComp),(self.Min1NameIso,float(self.Min1IsoComp)),(self.Min2NameIso,float(self.Min2IsoComp))], float(self.TempIso))
        elif 'CO2(AQ)' in SpeciesAq.columns:
            if self.setNumberMineralIso == 0:
                Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp], self.TempIso)
            elif self.setNumberMineralIso == 1:
                # Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp, self.Min1IsoComp], self.TempIso)
                Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, 
                [self.FluidIsoComp,(self.Min1NameIso,self.Min1IsoComp)], self.TempIso)
            elif self.setNumberMineralIso == 2:
                # Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, [self.FluidIsoComp, self.Min1IsoComp, self.Min2IsoComp], self.TempIso)
                Auto_iso_EQ36_CO2.computeisotopic(self.path_folder_Isotopic_EQ6, 
                [self.FluidIsoComp,(self.Min1NameIso,self.Min1IsoComp),(self.Min2NameIso,self.Min2IsoComp)], self.TempIso)


    def EQ6_species(self):
        """ Launch the window to plot the outputs of EQ6 """
        self.EQ6_species = EQ6_species_Window()
        self.EQ6_species.show()


def main():
    app = QApplication(sys.argv)
    form = Auto_EQ36_App()
    form.show()
    app.exec_()


if __name__ == '__main__':
    main()
