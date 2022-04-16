from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox, QWidget, QCheckBox, QFileDialog, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, QRect, QCoreApplication
import sys
import matplotlib
matplotlib.use('Qt5Agg')
import numpy as np
import matplotlib.pyplot as plt
# from mpl_toolkits import mplot3d
import pandas as pd
import ternary
import time
import tqdm


# Import all python files
import Auto_FR_EQ36
import Auto_ter_EQ36
import EQ36_Automate_Layout
import EQ6_species_list
import EQ6_species_list_Mode2
import eq6_output
import Mode_computation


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


        start_pos_solid_sol = 100 + len(self.reactants_Mode2.columns)*25
        self.verticalLayoutWidget_Mode2 = QWidget(self.verticalLayoutWidget)
        self.verticalLayoutWidget_Mode2.setGeometry(QRect(30, 30, 250, len(self.reactants_Mode2.columns)*25))
        self.verticalLayoutWidget_Mode2.setObjectName("verticalLayoutWidget")
        self.verticalLayout_minerals_Mode2 = QVBoxLayout(self.verticalLayoutWidget_Mode2)
        self.verticalLayout_minerals_Mode2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_minerals_Mode2.setObjectName("verticalLayout_minerals")
        self.verticalLayoutWidget_2_Mode2 = QWidget(self.verticalLayoutWidget)
        self.verticalLayoutWidget_2_Mode2.setGeometry(QRect(30, 20 + start_pos_solid_sol, 150, len(self.solid_solutions_Mode2.columns)*25))
        self.verticalLayoutWidget_2_Mode2.setObjectName("verticalLayoutWidget_2")
        self.verticalLayout_solid_sol_Mode2 = QVBoxLayout(self.verticalLayoutWidget_2_Mode2)
        self.verticalLayout_solid_sol_Mode2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_solid_sol_Mode2.setObjectName("verticalLayout_solid_sol")
        self.verticalLayoutWidget_3_Mode2 = QWidget(self.verticalLayoutWidget)
        self.verticalLayoutWidget_3_Mode2.setGeometry(QRect(350, 30, 150, len(self.species_concs_Mode2.columns)*25))
        self.verticalLayoutWidget_3_Mode2.setObjectName("verticalLayoutWidget_3")
        self.verticalLayout_aq_species_Mode2 = QVBoxLayout(self.verticalLayoutWidget_3_Mode2)
        self.verticalLayout_aq_species_Mode2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_aq_species_Mode2.setObjectName("verticalLayout_aq_species")
        self.verticalLayoutWidget_4_Mode2 = QWidget(self.verticalLayoutWidget)
        self.verticalLayoutWidget_4_Mode2.setGeometry(QRect(610, 30, 150, len(self.elements_Mode2.columns)*25))
        self.verticalLayoutWidget_4_Mode2.setObjectName("verticalLayoutWidget_4")
        self.verticalLayout_elements_Mode2 = QVBoxLayout(self.verticalLayoutWidget_4_Mode2)
        self.verticalLayout_elements_Mode2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_elements_Mode2.setObjectName("verticalLayout_elements")

        self.label_minerals_Mode2 = QLabel(self.verticalLayoutWidget)
        self.label_minerals_Mode2.setGeometry(QRect(30, 10, 150, 20))
        self.label_minerals_Mode2.setObjectName("label_minerals")
        self.label_solid_sol_Mode2 = QLabel(self.verticalLayoutWidget)
        self.label_solid_sol_Mode2.setGeometry(QRect(30, start_pos_solid_sol, 150, 20))
        self.label_solid_sol_Mode2.setObjectName("label_solid_sol")
        self.label_aq_species_Mode2 = QLabel(self.verticalLayoutWidget)
        self.label_aq_species_Mode2.setGeometry(QRect(350, 10, 150, 20))
        self.label_aq_species_Mode2.setObjectName("label_aq_species")
        self.label_elements_Mode2 = QLabel(self.verticalLayoutWidget)
        self.label_elements_Mode2.setGeometry(QRect(610, 10, 150, 20))
        self.label_elements_Mode2.setObjectName("label_elements")

        _translate = QCoreApplication.translate
        self.label_minerals_Mode2.setText(_translate("Form", "Mineral list:"))
        self.label_aq_species_Mode2.setText(_translate("Form", "Aqueous species list:"))
        self.label_solid_sol_Mode2.setText(_translate("Form", "Solid solution list:"))
        self.label_elements_Mode2.setText(_translate("Form", "Dissolved elements list:"))

        # Display the correct checkboxes in the window
        for i in range (len(self.reactants_Mode2.columns)):
            self.checkBox_minerals = QCheckBox(self.reactants_Mode2.columns[i])
            self.checkBox_minerals.setCheckState(Qt.Unchecked)
            self.verticalLayout_minerals_Mode2.addWidget(self.checkBox_minerals)
        for j in range (len(self.solid_solutions_Mode2.columns)):
            self.checkBox_solid_sol = QCheckBox(self.solid_solutions_Mode2.columns[j])
            self.checkBox_solid_sol.setCheckState(Qt.Unchecked)
            self.verticalLayout_solid_sol_Mode2.addWidget(self.checkBox_solid_sol)
        for k in range (len(self.species_concs_Mode2.columns)):
            self.checkBox_species = QCheckBox(self.species_concs_Mode2.columns[k])
            self.checkBox_species.setCheckState(Qt.Unchecked)
            self.verticalLayout_aq_species_Mode2.addWidget(self.checkBox_species)
        for l in range (len(self.elements_Mode2.columns)):
            self.checkBox_elements = QCheckBox(self.elements_Mode2.columns[l])
            self.checkBox_elements.setCheckState(Qt.Unchecked)
            self.verticalLayout_elements_Mode2.addWidget(self.checkBox_elements)


class EQ6_species_Window(QWidget, EQ6_species_list.Ui_Form):
    """Class to show the list of species from teh EQ6 run"""
    def __init__(self):
        super(self.__class__, self).__init__()
        self.setupUi(self)
        # Select the folder in which to read the EQ6 output and tab files
        self.pushButton_folder_EQ6_outputs.clicked.connect(self.folder_browse_EQ6_outputs)  # Specify the folder where the outputs of EQ6 are located
        
        # Fluid-rock ratios tab signals
        self.lineEdit_selection_run.editingFinished.connect(self.Run_selection)  # Select which run do you want to display
        self.pushButton_plot.clicked.connect(self.Plot_EQ6)  # Display the matplotlib window with the plot
        self.comboBox_nb_variables.activated.connect(self.nb_variables)
        self.comboBox_mode_selection.activated.connect(self.Mode)
        self.lineEdit_variable_1.editingFinished.connect(self.var1_name_selection)
        self.lineEdit_variable_2.editingFinished.connect(self.var2_name_selection)
        self.comboBox_logzi.activated.connect(self.selection_logzi)
        self.pushButton_species_selection.clicked.connect(self.species_selection_mode_2)  # Display the matplotlib window with the plot
        self.Layout_exist = 0 # Check if boxes have already been displayed to remove them before displaying a new fluid-rock ratio
        self.plot_mode = 1  # Default plot mode for comparison of different fluid-rock ratios
        self.nb_variables_to_plot = 1 # Default number of variable to plot for mode 1 of comparison of different fluid-rock ratios
        self.logzi_to_plot = -1  # Default value for the logzi to plot for Mode 2

        # Ternary tab signals
        self.pushButton_read.clicked.connect(self.Read_EQ6_outputs)
        self.comboBox_type_variables_ter.activated.connect(self.Vartype)
        self.comboBox_logzi_ter.activated.connect(self.Plotlogzi)
        self.comboBox_var_ter.activated.connect(self.GetVar)

    def Vartype(self, type_index):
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

    def PopulateAqueous(self):
        # Populate the combobox with the aqueous species names
        for i in range(len(self.species_concs_to_show.columns)):
            self.comboBox_var_ter.addItem(self.species_concs_to_show.columns[i])

    def PopulateMinerals(self):
        # Populate the combobox with the mineral names
        for i in range(len(self.reactants_to_show.columns)):
            self.comboBox_var_ter.addItem(self.reactants_to_show.columns[i])

    def PopulateSolidSol(self):
        # Populate the combobox with the solid solution names
        for i in range(len(self.solid_solutions_to_show.columns)):
            self.comboBox_var_ter.addItem(self.solid_solutions_to_show.columns[i])

    def GetVar(self, name_arg):
        # Get the logzi to plot
        self.var_to_plot= self.comboBox_var_ter.itemText(name_arg)

    def Plotlogzi(self, logzi_index):
    # Get the selected variable name to plot
        self.logzi_to_plot = self.comboBox_logzi_ter.itemText(logzi_index)

    def Read_EQ6_outputs(self):
        """ Read the tab and output files from the folder """
        self.df = pd.read_csv(self.path_folder_EQ6_outputs+'/List_proportions.csv')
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
            self.points.append([self.A[i],self.B[i],self.C[i]])

        # Get the fluid rock ratio for computing modes
        # self.FR_ratio = self.df['FR_ratio'].iloc[0]
        self.FR_ratio = 1

        # List of compositional variables
        self.reactants_tot = []                 # Minerals (both reactants and products)
        self.solid_solutions_tot = []           # Solid solution proportions
        self.species_concs_tot = []             # Aqueous species log conc
        self.elements_tot = []                  # Dissolved elements
        self.solids_tot = []                    # Created and destroyed solids
        self.pH_to_show = []                    # pH
        self.fO2_to_show = []                   # fO2
        for i in range(len(self.A)):
            self.Mode_minerals = Mode_computation.Mode(self.path_folder_EQ6_outputs+'/input_' + str(i),
                                                       self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       self.path_folder_EQ6_outputs+'/output_' + str(i),
                                                       self.FR_ratio)
            Advance = 100 * i / len(self.runs)
            self.progressBar_read.setValue(int(Advance))
            float_i = float(i)
            self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
            self.minerals = self.output.minerals
            self.solid_solutions = self.output.solid_solutions
            self.elements = self.output.elements
            self.species_concs = self.output.species_concs
            self.reactants = self.output.destroyed_reactants
            self.reactants = self.reactants.drop(['time, d'], axis=1)
            self.reactants = self.reactants.drop(['log days'], axis=1)

            # Look at the minerals and reactants index to see which logzi might be missing each ones
            missing_in_minerals = set(self.reactants.index.tolist()).difference(self.minerals.index.tolist())
            missing_in_reactants = set(self.minerals.index.tolist()).difference(self.reactants.index.tolist())

            # Adds the missing products in the reactants dataframe
            if len(missing_in_reactants) > 0:
                serie_reactants = np.zeros([len(missing_in_reactants),len(self.reactants.columns)])
                adding_reactants = pd.DataFrame(serie_reactants, columns=self.reactants.columns, index=missing_in_reactants)
                self.reactants = self.reactants.append(adding_reactants)

            # Adds the missing reactants in the products dataframe
            if len(missing_in_minerals) > 0:
                serie_minerals = np.zeros([len(missing_in_minerals),len(self.minerals.columns)])
                adding_minerals = pd.DataFrame(serie_minerals, columns=self.minerals.columns, index=missing_in_minerals)
                self.minerals = pd.concat([self.minerals,adding_minerals])

            # Sort both dataframes
            self.minerals = self.minerals.sort_index()
            self.reactants = self.reactants.sort_index()

            # Rename the reactants and products
            for i in self.reactants.columns:
                new_names = str(i) + ' reactants'
                self.reactants.rename(columns={i : new_names}, inplace=True)
            for i in self.minerals.columns:
                i_new = " ".join([str(i),'products'])
                self.minerals.rename(columns={i : i_new}, inplace=True)
                self.reactants[i_new] = self.minerals[i_new].values # Adds the renamed products to the reactants dataframe
            self.solids = self.output.created_and_destroyed
            self.logzi = np.array(self.output.table_pH.index)
            self.pH = np.array(self.output.pH)
            self.T = np.array(self.output.T)
            self.fO2 = np.array(self.output.fO2)

            # select the aqueous species that have concentrations above 10E-5
            self.species_concs_show = self.species_concs
            col_keep = []
            for m in self.species_concs_show.columns:
                self.species_concs_show.loc[self.species_concs_show[m] >= -5, m + 'thh'] = 'True'
                self.species_concs_show.loc[self.species_concs_show[m] < -5, m + 'thh'] = 'False'
                for i in self.species_concs_show[m + 'thh']:
                    if i == 'True':
                        col_keep.append(m)
            col_keep = list(dict.fromkeys(col_keep))
            self.species_concs_show = self.species_concs_show[col_keep]

            self.reactants_tot.append(self.reactants.iloc[[0, self.logzi_to_plot]])
            self.solid_solutions_tot.append(self.solid_solutions.iloc[[0, self.logzi_to_plot]])
            self.species_concs_tot.append(self.species_concs_show.iloc[[0, self.logzi_to_plot]])
            self.elements_tot.append(self.elements.iloc[[0, self.logzi_to_plot]])
            self.solids_tot.append(self.solids.iloc[[0, self.logzi_to_plot]])
            if float_i == 0:
                self.pH_to_show.append(self.pH[self.logzi_to_plot])
                self.fO2_to_show.append(self.fO2[self.logzi_to_plot])
            elif float_i > 0:
                self.pH_to_show.append(self.pH[self.logzi_to_plot])
                self.fO2_to_show.append(self.fO2[self.logzi_to_plot])

        # Concatenate the dataframe from each runs into a single dataframe
        self.reactants_to_show = pd.concat(self.reactants_tot)
        self.solid_solutions_to_show = pd.concat(self.solid_solutions_tot)
        self.species_concs_to_show = pd.concat(self.species_concs_tot)
        self.elements_to_show = pd.concat(self.elements_tot)
        self.solids_to_show = pd.concat(self.solids_tot)

        # Drops the first reaction progress
        self.reactants_to_show = self.reactants_to_show.drop(index=-999)
        self.solid_solutions_to_show = self.solid_solutions_to_show.drop(index=-999)
        self.species_concs_to_show = self.species_concs_to_show.drop(index=-999)
        self.elements_to_show = self.elements_to_show.drop(index=-999)
        self.solids_to_show = self.solids_to_show.drop(index=-999)


    def folder_browse_EQ6_outputs(self):
        """ Path for the folder where EQ6 outputs files are located """
        self.path_folder_EQ6_outputs = QFileDialog.getExistingDirectory(self, "Select the folder with EQ6 outputs files", "Desktop")


    def Run_selection(self):
        """ Update which run is selected and reads the corresponding EQ6 output file"""        
        self.selected_run = self.lineEdit_selection_run.text()
        
        # Clear the window of any boxes from a previous selection
        if self.Layout_exist == 1:
            for i in reversed(range(self.verticalLayout_minerals.count())): 
                self.verticalLayout_minerals.itemAt(i).widget().setParent(None)
            if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
                for i in reversed(range(self.verticalLayout_solid_sol.count())): 
                    self.verticalLayout_solid_sol.itemAt(i).widget().setParent(None)
            for i in reversed(range(self.verticalLayout_aq_species.count())): 
                self.verticalLayout_aq_species.itemAt(i).widget().setParent(None)
            for i in reversed(range(self.verticalLayout_elements.count())): 
                self.verticalLayout_elements.itemAt(i).widget().setParent(None)
            self.label_minerals.clear()
            if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
                self.label_solid_sol.clear()
            self.label_aq_species.clear()
            self.label_elements.clear()

        # Reads the .csv file to locate the correct fluid-rock ratio for mineral modes computation
        self.df = pd.read_csv(self.path_folder_EQ6_outputs+'/List_F-R_ratios.csv')
        self.runs = self.df['Run #']
        self.FR_ratios = self.df['Fluid-rock ratios']
        
        # Create the modes for the mienrals
        self.Mode_minerals = Mode_computation.Mode(self.path_folder_EQ6_outputs+'/input_' + str(self.selected_run),
                                                   self.path_folder_EQ6_outputs+'/tab_' + str(self.selected_run),
                                                   self.path_folder_EQ6_outputs+'/output_' + str(self.selected_run),
                                                   self.FR_ratios.iloc[self.selected_run])

        # Reads the corresponding EQ6 output file
        self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(self.selected_run),
                                       output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(self.selected_run))
        self.minerals = self.output.minerals
        self.solid_solutions = self.output.solid_solutions
        self.elements = self.output.elements
        self.species_concs = self.output.species_concs
        self.reactants = self.output.destroyed_reactants
        self.reactants = self.reactants.drop(['time, d'], axis=1)
        self.reactants = self.reactants.drop(['log days'], axis=1)
        missing_in_minerals = set(self.reactants.index.tolist()).difference(self.minerals.index.tolist())
        missing_in_reactants = set(self.minerals.index.tolist()).difference(self.reactants.index.tolist())
        if len(missing_in_reactants) > 0:
            serie_reactants = -999 * np.ones([len(missing_in_reactants),len(self.reactants.columns)])
            adding_reactants = pd.DataFrame(serie_reactants, columns=self.reactants.columns, index=missing_in_reactants)
            self.reactants = self.reactants.append(adding_reactants)
        if len(missing_in_minerals) > 0:
            serie_minerals = -999 * np.ones([len(missing_in_minerals),len(self.minerals.columns)])
            adding_minerals = pd.DataFrame(serie_minerals, columns=self.minerals.columns, index=missing_in_minerals)
            self.minerals = self.minerals.append(adding_minerals)
        self.minerals = self.minerals.sort_index()
        self.reactants = self.reactants.sort_index()
        for i in self.reactants.columns:
            new_names = str(i) + ' reactants'
            self.reactants.rename(columns={i : new_names}, inplace=True)
        for i in self.minerals.columns:
            i_new = " ".join([str(i),'products'])
            self.minerals.rename(columns={i : i_new}, inplace=True)
            self.reactants[i_new] = self.minerals[i_new].values
        self.reactants = self.reactants.replace(-999, np.NaN)
        self.solids = self.output.created_and_destroyed
        self.logzi = np.array(self.output.table_pH.index)
        self.pH = np.array(self.output.pH)
        self.T = np.array(self.output.T)
        self.fO2 = np.array(self.output.fO2)


        # select the aqueous species that have concentrations above 10E-4
        self.species_concs_show = self.species_concs
        col_keep = []
        for m in self.species_concs_show.columns:
            self.species_concs_show.loc[self.species_concs_show[m] >= -5, m + 'thh'] = 'True'
            self.species_concs_show.loc[self.species_concs_show[m] < -5, m + 'thh'] = 'False'
            for i in self.species_concs_show[m + 'thh']:
                if i == 'True':
                    col_keep.append(m)
        col_keep = list(dict.fromkeys(col_keep))
        self.species_concs_show = self.species_concs_show[col_keep]


        # Populate the window with checkboxes
        self.Layout_exist = 1
        start_pos_solid_sol = 150 + len(self.reactants.columns)*25
        self.verticalLayoutWidget = QWidget(self.tab_single_FR)
        self.verticalLayoutWidget.setGeometry(QRect(30, 80, 250, len(self.reactants.columns)*25))
        self.verticalLayoutWidget.setObjectName("verticalLayoutWidget")
        self.verticalLayout_minerals = QVBoxLayout(self.verticalLayoutWidget)
        self.verticalLayout_minerals.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_minerals.setObjectName("verticalLayout_minerals")
        if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
            self.verticalLayoutWidget_2 = QWidget(self.tab_single_FR)
            self.verticalLayoutWidget_2.setGeometry(QRect(30, 20 + start_pos_solid_sol, 150, len(self.solid_solutions.columns)*25))
            self.verticalLayoutWidget_2.setObjectName("verticalLayoutWidget_2")
            self.verticalLayout_solid_sol = QVBoxLayout(self.verticalLayoutWidget_2)
            self.verticalLayout_solid_sol.setContentsMargins(0, 0, 0, 0)
            self.verticalLayout_solid_sol.setObjectName("verticalLayout_solid_sol")
        self.verticalLayoutWidget_3 = QWidget(self.tab_single_FR)
        self.verticalLayoutWidget_3.setGeometry(QRect(350, 80, 150, len(self.species_concs_show.columns)*25))
        self.verticalLayoutWidget_3.setObjectName("verticalLayoutWidget_3")
        self.verticalLayout_aq_species = QVBoxLayout(self.verticalLayoutWidget_3)
        self.verticalLayout_aq_species.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_aq_species.setObjectName("verticalLayout_aq_species")
        self.verticalLayoutWidget_4 = QWidget(self.tab_single_FR)
        self.verticalLayoutWidget_4.setGeometry(QRect(610, 80, 150, len(self.elements.columns)*25))
        self.verticalLayoutWidget_4.setObjectName("verticalLayoutWidget_4")
        self.verticalLayout_elements = QVBoxLayout(self.verticalLayoutWidget_4)
        self.verticalLayout_elements.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_elements.setObjectName("verticalLayout_elements")

        self.label_minerals = QLabel(self.tab_single_FR)
        self.label_minerals.setGeometry(QRect(30, 60, 150, 20))
        self.label_minerals.setObjectName("label_minerals")
        if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
            self.label_solid_sol = QLabel(self.tab_single_FR)
            self.label_solid_sol.setGeometry(QRect(30, start_pos_solid_sol, 150, 20))
            self.label_solid_sol.setObjectName("label_solid_sol")
        self.label_aq_species = QLabel(self.tab_single_FR)
        self.label_aq_species.setGeometry(QRect(350, 60, 150, 20))
        self.label_aq_species.setObjectName("label_aq_species")
        self.label_elements = QLabel(self.tab_single_FR)
        self.label_elements.setGeometry(QRect(610, 60, 150, 20))
        self.label_elements.setObjectName("label_elements")

        _translate = QCoreApplication.translate
        self.label_minerals.setText(_translate("Form", "Mineral list:"))
        self.label_aq_species.setText(_translate("Form", "Aqueous species list:"))
        if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
            self.label_solid_sol.setText(_translate("Form", "Solid solution list:"))
        self.label_elements.setText(_translate("Form", "Dissolved elements list:"))


        # Display the correct checkboxes in the window
        for i in range (len(self.reactants.columns)):
            self.checkBox_minerals = QCheckBox(self.reactants.columns[i])
            self.checkBox_minerals.setCheckState(Qt.Unchecked)
            self.verticalLayout_minerals.addWidget(self.checkBox_minerals)
        if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
            for j in range (len(self.solid_solutions.columns)):
                self.checkBox_solid_sol = QCheckBox(self.solid_solutions.columns[j])
                self.checkBox_solid_sol.setCheckState(Qt.Unchecked)
                self.verticalLayout_solid_sol.addWidget(self.checkBox_solid_sol)
        for k in range (len(self.species_concs_show.columns)):
            self.checkBox_species = QCheckBox(self.species_concs_show.columns[k])
            self.checkBox_species.setCheckState(Qt.Unchecked)
            self.verticalLayout_aq_species.addWidget(self.checkBox_species)
        for l in range (len(self.elements.columns)):
            self.checkBox_elements = QCheckBox(self.elements.columns[l])
            self.checkBox_elements.setCheckState(Qt.Unchecked)
            self.verticalLayout_elements.addWidget(self.checkBox_elements)

        self.tabWidget.update()


    def Mode(self, mode_index):
        if self.comboBox_mode_selection.itemText(mode_index) == 'Use reaction progress as independent variable':
            self.plot_mode = 1
            self.label_title_mode_1.setEnabled(True)
            self.label_nb_variables.setEnabled(True)
            self.label_variable_1.setEnabled(True)
            self.label_variable_2.setEnabled(False)
            self.comboBox_nb_variables.setEnabled(True)
            self.lineEdit_variable_1.setEnabled(True)
            self.lineEdit_variable_2.setEnabled(False)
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
            self.lineEdit_variable_1.setEnabled(False)
            self.lineEdit_variable_2.setEnabled(False)  


    def nb_variables(self, variable_index):
        if self.comboBox_nb_variables.itemText(variable_index) == '1 variable':
            self.nb_variables_to_plot = 1
            self.label_variable_2.setEnabled(False)
            self.label_variable_2.setEnabled(False) 
        elif self.comboBox_nb_variables.itemText(variable_index) == '2 variable':
            self.nb_variables_to_plot = 2
            self.label_variable_2.setEnabled(True)
            self.label_variable_2.setEnabled(True)


    def var1_name_selection(self):
        self.var1_name = self.lineEdit_variable_1.text()

    def var2_name_selection(self):
        self.var2_name = self.lineEdit_variable_2.text()


    def selection_logzi(self, logzi_index):
        self.logzi_to_plot = None
        if self.comboBox_logzi.itemText(logzi_index) == 'Last':
            self.logzi_to_plot = -1
        elif self.comboBox_logzi.itemText(logzi_index) == 'Penultieme':
            self.logzi_to_plot = -2
        elif self.comboBox_logzi.itemText(logzi_index) == 'Ante penultieme':
            self.logzi_to_plot = -3

    def species_selection_mode_2(self):
        self.df = pd.read_csv(self.path_folder_EQ6_outputs+'/List_F-R_ratios.csv')
        self.runs = self.df['Run #']
        self.FR_ratios = self.df['Fluid-rock ratios']

        # List of compositional variables
        self.reactants_tot = []                 # Minerals (both reactants and products)
        self.solid_solutions_tot = []           # Solid solution proportions
        self.species_concs_tot = []             # Aqueous species log conc
        self.elements_tot = []                  # Dissolved elements
        self.solids_tot = []                    # Created and destroyed solids
        self.pH_to_show = []                    # pH
        self.fO2_to_show = []                   # fO2
        for i in self.runs:
            float_i = float(i)
            self.Mode_minerals = Mode_computation.Mode(self.path_folder_EQ6_outputs+'/input_' + str(i),
                                                       self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       self.path_folder_EQ6_outputs+'/output_' + str(i),
                                                       self.FR_ratios.iloc[i])
            self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
            self.minerals = self.output.minerals
            self.solid_solutions = self.output.solid_solutions
            self.elements = self.output.elements
            self.species_concs = self.output.species_concs
            self.reactants = self.output.destroyed_reactants
            self.reactants = self.reactants.drop(['time, d'], axis=1)
            self.reactants = self.reactants.drop(['log days'], axis=1)
            missing_in_minerals = set(self.reactants.index.tolist()).difference(self.minerals.index.tolist())
            missing_in_reactants = set(self.minerals.index.tolist()).difference(self.reactants.index.tolist())
            if len(missing_in_reactants) > 0:
                serie_reactants = np.zeros([len(missing_in_reactants),len(self.reactants.columns)])
                adding_reactants = pd.DataFrame(serie_reactants, columns=self.reactants.columns, index=missing_in_reactants)
                self.reactants = self.reactants.append(adding_reactants)
            if len(missing_in_minerals) > 0:
                serie_minerals = np.zeros([len(missing_in_minerals),len(self.minerals.columns)])
                adding_minerals = pd.DataFrame(serie_minerals, columns=self.minerals.columns, index=missing_in_minerals)
                self.minerals = self.minerals.append(adding_minerals)
            self.minerals = self.minerals.sort_index()
            self.reactants = self.reactants.sort_index()
            for i in self.reactants.columns:
                new_names = str(i) + ' reactants'
                self.reactants.rename(columns={i : new_names}, inplace=True)
            for i in self.minerals.columns:
                i_new = " ".join([str(i),'products'])
                self.minerals.rename(columns={i : i_new}, inplace=True)
                self.reactants[i_new] = self.minerals[i_new].values
            self.solids = self.output.created_and_destroyed
            self.logzi = np.array(self.output.table_pH.index)
            self.pH = np.array(self.output.pH)
            self.T = np.array(self.output.T)
            self.fO2 = np.array(self.output.fO2)

            # select the aqueous species that have concentrations above 10E-4
            self.species_concs_show = self.species_concs
            col_keep = []
            for m in self.species_concs_show.columns:
                self.species_concs_show.loc[self.species_concs_show[m] >= -5, m + 'thh'] = 'True'
                self.species_concs_show.loc[self.species_concs_show[m] < -5, m + 'thh'] = 'False'
                for i in self.species_concs_show[m + 'thh']:
                    if i == 'True':
                        col_keep.append(m)
            col_keep = list(dict.fromkeys(col_keep))
            self.species_concs_show = self.species_concs_show[col_keep]

            self.reactants_tot.append(self.reactants.iloc[[0, self.logzi_to_plot]])
            self.solid_solutions_tot.append(self.solid_solutions.iloc[[0, self.logzi_to_plot]])
            self.species_concs_tot.append(self.species_concs_show.iloc[[0, self.logzi_to_plot]])
            self.elements_tot.append(self.elements.iloc[[0, self.logzi_to_plot]])
            self.solids_tot.append(self.solids.iloc[[0, self.logzi_to_plot]])
            if float_i == 0:
                self.pH_to_show = self.pH[self.logzi_to_plot]
                self.fO2_to_show = self.fO2[self.logzi_to_plot]
            elif float_i > 0:
                pass
                # self.pH_to_show.append(self.pH[self.logzi_to_plot])
                # self.fO2_to_show.append(self.fO2[self.logzi_to_plot])

        self.reactants_to_show = pd.concat(self.reactants_tot)
        self.reactants_to_show = self.reactants_to_show.drop(index=-999)
        self.solid_solutions_to_show = pd.concat(self.solid_solutions_tot)
        self.solid_solutions_to_show = self.solid_solutions_to_show.drop(index=-999)
        self.species_concs_to_show = pd.concat(self.species_concs_tot)
        self.species_concs_to_show = self.species_concs_to_show.drop(index=-999)
        self.elements_to_show = pd.concat(self.elements_tot)
        self.elements_to_show = self.elements_to_show.drop(index=-999)
        self.solids_to_show = pd.concat(self.solids_tot)
        self.solids_to_show = self.solids_to_show.drop(index=-999)

        # Display the window to select the species, minerals, elements, etc to plot.
        self.EQ6_species_Mode2 = EQ6_species_Mode2_Window(self.reactants_to_show, self.solid_solutions_to_show, self.species_concs_to_show, self.elements_to_show, self.pH_to_show, self.fO2_to_show)
        self.EQ6_species_Mode2.show()



    def Plot_EQ6(self):
        """ Generates the plot """

        # Single fluid-rock ratio plotting section
        if self.tabWidget.currentIndex() == 0:
            # Select which minerals, solid solutions and species to plot by looking at the checkboxes checked
            self.checked_minerals_list = []
            self.checked_species_conc_list = []
            if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
                self.checked_solid_sol_list = []
            self.checked_elements_list = []
            for i in range(self.verticalLayout_minerals.count()):
                chBox = self.verticalLayout_minerals.itemAt(i).widget()
                if chBox.isChecked():
                    self.checked_minerals_list.append(chBox.text())
            for i in range(self.verticalLayout_aq_species.count()):
                chBox = self.verticalLayout_aq_species.itemAt(i).widget()
                if chBox.isChecked():
                    self.checked_species_conc_list.append(chBox.text())
            if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
                for i in range(self.verticalLayout_solid_sol.count()):
                    chBox = self.verticalLayout_solid_sol.itemAt(i).widget()
                    if chBox.isChecked():
                        self.checked_solid_sol_list.append(chBox.text())
            for i in range(self.verticalLayout_elements.count()):
                chBox = self.verticalLayout_elements.itemAt(i).widget()
                if chBox.isChecked():
                    self.checked_elements_list.append(chBox.text())


            # Plotting section
            fig1, ax = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
            for mi in self.checked_minerals_list:
                ax[0].plot(self.reactants.index[1:], self.reactants[mi].iloc[1:], '-o', lw=3, ms=2.5, label=mi)
            ax[0].legend()
            ax[0].set_ylabel('Minerals (log moles)')
            ax[0].set_title('Moles of mineral')
            ax[0].set_xlabel('Reaction progress (log zi)')
            # ax[0].set_ylim([-8,1])
            if "skip" in filter(lambda x: isinstance(x, str), self.solid_solutions):
                for mi in self.checked_solid_sol_list:
                    ax[1].plot(self.solid_solutions.index[1:], self.solid_solutions[mi].iloc[1:], '-o', lw=3, ms=2.5, label=mi)
                ax[1].legend()
                ax[1].set_ylabel('Molar proportion')
                ax[1].set_xlabel('Reaction progress (log zi)')
                ax[1].set_title('End-member proportions')
            else:
                ax[0].set_xlabel('Reaction progress (log zi)')
            fig1.tight_layout()

            fig2, axis = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
            for sp in self.checked_species_conc_list:
                axis[0].plot(self.species_concs_show.index[1:], self.species_concs_show[sp].iloc[1:], '-o', lw=3, ms=2.5, label=sp)
            axis[0].legend()
            axis[0].set_ylabel('Concentration (log moles)')
            axis[0].set_title('Concentration of aqueous species')
            for el in self.checked_elements_list:
                axis[1].plot(self.elements.index[1:], self.elements[el].iloc[1:], '-o', lw=3, ms=2.5, label=el)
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
            self.df = pd.read_csv(self.path_folder_EQ6_outputs+'/List_F-R_ratios.csv')
            self.runs = self.df['Run #']
            self.FR_ratios = self.df['Fluid-rock ratios']

            if self.plot_mode == 1:
                if self.nb_variables_to_plot == 1:
                    self.logzi = []
                    self.var1_concs = []
                    self.total_FR_ratios = []
                    for i in self.runs:
                        self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
                        self.species_concs = self.output.species_concs
                        self.minerals = self.output.minerals
                        for j in range(1, len(self.species_concs[self.var1_name])):
                            self.logzi.append(self.output.species_concs.index[j])
                            self.var1_concs.append(self.species_concs[self.var1_name].iloc[j])
                            self.total_FR_ratios.append(self.FR_ratios[i])


                    fig = plt.figure()
                    ax = plt.axes(projection='3d')
                    surf  = ax.plot_trisurf(self.logzi, self.total_FR_ratios, self.var1_concs, label=self.var1_name)
                    surf._edgecolors2d = surf._edgecolor3d
                    surf._facecolors2d = surf._facecolor3d
                    ax.set_zlim(-5, 0)
                    ax.set_xlim(-8, 2)
                    ax.legend()
                    ax.set_title('Surface plot')
                    ax.set_xlabel("log zi")
                    ax.set_ylabel("Fluid-rock ratio")
                    ax.set_zlabel("log mole conc")

                elif self.nb_variables_to_plot == 2:
                    self.logzi = []
                    self.var1_concs = []
                    self.var2_concs = []
                    self.total_FR_ratios = []
                    for i in self.runs:
                        self.output = eq6_output.eq6output(tab_filepath=self.path_folder_EQ6_outputs+'/tab_' + str(i),
                                                       output_filepath=self.path_folder_EQ6_outputs+'/output_' + str(i))
                        self.species_concs = self.output.species_concs
                        self.minerals = self.output.minerals
                        for j in range(1, len(self.species_concs[self.var1_name])):
                            self.logzi.append(self.output.species_concs.index[j])
                            self.var1_concs.append(self.species_concs[self.var1_name].iloc[j])
                            self.var2_concs.append(self.species_concs[self.var2_name].iloc[j])
                            self.total_FR_ratios.append(self.FR_ratios[i])


                    fig = plt.figure()
                    ax = plt.axes(projection='3d')
                    surf1 = ax.plot_trisurf(self.logzi, self.total_FR_ratios, self.var1_concs, label=self.var1_name)
                    surf2 = ax.plot_trisurf(self.logzi, self.total_FR_ratios, self.var2_concs, label=self.var2_name)
                    surf1._edgecolors2d = surf1._edgecolor3d
                    surf1._facecolors2d = surf1._facecolor3d
                    surf2._edgecolors2d = surf2._edgecolor3d
                    surf2._facecolors2d = surf2._facecolor3d
                    ax.set_zlim(-5, 0)
                    ax.set_xlim(-8, 2)
                    ax.set_title('Surface plot')
                    ax.set_xlabel("log zi")
                    ax.set_ylabel("Fluid-rock ratio")
                    ax.set_zlabel("log mole conc")

            elif self.plot_mode == 2:
               # Select which minerals, solid solutions and species to plot by looking at the checkboxes checked for Mode 2
                self.checked_minerals_list_Mode2 = []
                self.checked_species_conc_list_Mode2 = []
                self.checked_solid_sol_list_Mode2 = []
                self.checked_elements_list_Mode2 = []
                for i in range(self.EQ6_species_Mode2.verticalLayout_minerals_Mode2.count()):
                    chBox = self.EQ6_species_Mode2.verticalLayout_minerals_Mode2.itemAt(i).widget()
                    if chBox.isChecked():
                        self.checked_minerals_list_Mode2.append(chBox.text())
                for i in range(self.EQ6_species_Mode2.verticalLayout_aq_species_Mode2.count()):
                    chBox = self.EQ6_species_Mode2.verticalLayout_aq_species_Mode2.itemAt(i).widget()
                    if chBox.isChecked():
                        self.checked_species_conc_list_Mode2.append(chBox.text())
                for i in range(self.EQ6_species_Mode2.verticalLayout_solid_sol_Mode2.count()):
                    chBox = self.EQ6_species_Mode2.verticalLayout_solid_sol_Mode2.itemAt(i).widget()
                    if chBox.isChecked():
                        self.checked_solid_sol_list_Mode2.append(chBox.text())
                for i in range(self.EQ6_species_Mode2.verticalLayout_elements_Mode2.count()):
                    chBox = self.EQ6_species_Mode2.verticalLayout_elements_Mode2.itemAt(i).widget()
                    if chBox.isChecked():
                        self.checked_elements_list_Mode2.append(chBox.text())

                # Plotting section for Mode 2
                fig1, ax = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
                for mi in self.checked_minerals_list_Mode2:
                    ax[0].plot(self.FR_ratios, self.reactants_to_show[mi], label=mi)
                ax[0].legend()
                ax[0].set_ylabel('Minerals (log moles)')
                ax[0].set_title('Moles of mineral')
                for mi in self.checked_solid_sol_list_Mode2:
                    ax[1].plot(self.FR_ratios, self.solid_solutions_to_show[mi], label=mi)
                ax[1].legend()
                ax[1].set_ylabel('Molar proportion')
                ax[1].set_xlabel('Fluid-rock ratio')
                ax[1].set_title('End-member proportions')
                fig1.tight_layout()

                fig2, axis = plt.subplots(nrows=2, ncols=1, figsize=(9, 12))
                for sp in self.checked_species_conc_list_Mode2:
                    axis[0].plot(self.FR_ratios, self.species_concs_to_show[sp], label=sp)
                axis[0].legend()
                axis[0].set_ylabel('Concentration (log moles)')
                axis[0].set_title('Concentration of aqueous species')
                for el in self.checked_elements_list_Mode2:
                    axis[1].plot(self.FR_ratios, self.elements_to_show[el], label=el)
                axis[1].legend()
                axis[1].set_ylabel('Dissolved elements (mol/kg)')
                axis[1].set_xlabel('Fluid-rock ratio')
                fig2.tight_layout()

        # Ternary plot
        if self.tabWidget.currentIndex() == 2:

            if self.variable == 1:
                self.to_plot = self.species_concs_to_show[self.var_to_plot].values
            elif self.variable == 2:
                self.to_plot = self.reactants_to_show[self.var_to_plot].values
            elif self.variable == 3:
                self.to_plot = self.solid_solutions_to_show[self.var_to_plot].values
            elif self.variable == 4:
                self.to_plot = self.pH_to_show
            elif self.variable == 5:
                self.to_plot = self.fO2_to_show

            self.min_plot = np.min(self.to_plot)
            self.max_plot = np.max(self.to_plot)
            self.amplitude = self.max_plot - self.min_plot

            # Normalization of the variable
            self.tt = []
            for i in range (len(self.to_plot)):
                self.tt.append(self.to_plot[i]- self.min_plot/self.amplitude)

            ## Boundary and Gridlines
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

            # Plots points
            tax.scatter(self.points, vmax=max(self.tt), colormap=plt.cm.viridis, colorbar=True, c=self.tt, cmap=plt.cm.viridis)

            # Remove default Matplotlib Axes
            tax.clear_matplotlib_ticks()

        # Show the window with the plot
        if self.tabWidget.currentIndex() <= 1:
            plt.show()
        elif self.tabWidget.currentIndex() == 2:
            ternary.plt.show()


class Auto_EQ36_App(QMainWindow, EQ36_Automate_Layout.Ui_MainWindow):

    def __init__(self):
        super(self.__class__, self).__init__()
        self.setupUi(self)

        self.nb_ratios = None
        self.current_ratio = None
        self.high_ratio = None
        self.path_folder_FR_EQ3 = None
        self.path_folder_FR_EQ6 = None
        self.path_folder_ternary_EQ3 = None
        self.path_folder_ternary_EQ6 = None
        self.resolution = 1

        self.home()


    def home(self):
        """ Connect the GUI to the different functions """
        self.actionQuit.triggered.connect(self.close_application)
        self.tabAutomate.currentChanged.connect(self.Run_type)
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


    def close_application(self):
        """ Display a message if the user click "Quit Auto_EQ36 to make sure the user wants to quit the application" """
        choice = QMessageBox.question(self, 'Quit!?',
                                      "Do you really want to quit the application? Any unsaved changes will be lost.",
                                      QMessageBox.Yes | QMessageBox.No)
        if choice == QMessageBox.Yes:
            sys.exit()
        else:
            pass

    def Run_type(self, selected_tab):
        """ Define which type of run the user wants to do. This change when the user click on a different tab. """
        global Analyses_type_value
        Analyses_type_value = None
        currentIndex = self.tabAutomate.currentIndex()
        if currentIndex == 0:
            Run_type_value = 1
        elif currentIndex == 1:
            Run_type_value = 2
        elif currentIndex ==2:
            Run_type_value = 3

    def folder_browse_FR_EQ3(self):
        # Get the path for the EQ3 folder for fluid-rock ratios mode
        self.path_folder_FR_EQ3 = QFileDialog.getExistingDirectory(self, "Select the folder with EQ3 files", "Desktop")  # Path for EQ3 folder for fluid/rock ratio batches

    def folder_browse_FR_EQ6(self):
        # Get the path for the EQ6 folder for fluid-rock ratios mode
        self.path_folder_FR_EQ6 = QFileDialog.getExistingDirectory(self, "Select the folder with EQ6 files", "Desktop")  # Path for EQ6 folder for fluid/rock ratio batches

    def folder_browse_ter_EQ3(self):
        # Get the path for the EQ3 folder for ternary mode
        self.path_folder_ternary_EQ3 = QFileDialog.getExistingDirectory(self, "Select the folder with EQ3 files", "Desktop")  # Path for EQ3 folder for ternary composition batches

    def folder_browse_ter_EQ6(self):
        # Get the path for the EQ6 folder for ternary mode
        self.path_folder_ternary_EQ6 = QFileDialog.getExistingDirectory(self, "Select the folder with EQ6 files", "Desktop")  # Path for EQ6 folder for ternary composition batches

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

    def Run_FR(self):
        """ Launch the script that automatize the batch run of EQ3-6 with different fluid/rock ratios """
        Auto_FR_EQ36.Run_batches(self.path_folder_FR_EQ3, self.path_folder_FR_EQ6, self.nb_ratios, self.current_ratio, self.high_ratio)

    def Run_ter(self):
        """ Launch the script that automatize the batch run of EQ3-6 with different ternary compositions """

        # Assemble the mineral names into a list
        self.minerals_ter = [self.min1, self.min2, self.min3]

        # Execute the computation
        Auto_ter_EQ36.Run_batches(self.path_folder_ternary_EQ3, self.path_folder_ternary_EQ6, self.resolution, self.ter_FR_ratio, self.minerals_ter)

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