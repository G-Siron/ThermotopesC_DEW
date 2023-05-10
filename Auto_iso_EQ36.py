import numpy as np
import os
import pandas as pd
from PyQt5.QtWidgets import QMessageBox


def fractionation(T_K, Ap, A, B, C):
    Frac_factor = Ap * (10**8/T_K**3)+A * (10**6/T_K**2)+B * (10**3/T_K)+C
    return Frac_factor


# def run_EQ3(path_folder_EQ3):
#     """ Run EQ3 from the folder EQ3run """
#     os.chdir(path_folder_EQ3)  # Set EQ3 folder as working directory
#     os.system("./EQ3")  # Run EQ3


# def read_EQ3_output():
#     """ Read EQ3 pickup file to copy the output part (sepciation) """
#     file_EQ3 = open('pickup', 'r')
#     global output_EQ3
#     output_EQ3 = []
#     for num, line in enumerate(file_EQ3, 1):
#         output_EQ3.append(line)


# def modify_EQ6_input(path_folder_EQ6):
#     """ Modify the end of an already existing input file to change the speciation of the interacting fluid from EQ3 """
#     os.chdir(path_folder_EQ6)   # Set EQ6 folder as working directory

#     """ Locate the part to delete """
#     input_EQ6 = []
#     lookup_pickup = '* pickup file written by eq3nr'
#     file_EQ6 = open('input', 'r')
#     for num, line in enumerate(file_EQ6, 0):
#         input_EQ6.append(line)
#         if lookup_pickup in line:
#             num1 = num
#     input_rm = input_EQ6[num1:]
#     file_EQ6.close()

#     """ Remove the part to delete """
#     fin = open('input')
#     fout = open('input_temp', "w+")
#     for num, line in enumerate(fin, 0):
#         if num >= num1:
#             for str_line in input_rm:
#                 line = line.replace(str_line, "")
#         fout.write(line)
#     fout.close()
#     fin.close()

#     """ Write the last part of pickup file from EQ3 at the end of EQ6 input """
#     with open('input_temp', 'a') as new_file:
#         for i in range(len(output_EQ3)):
#             new_file.write(output_EQ3[i])
#     new_file.close()


# def create_ratios_EQ6(nb_ratios, current_ratio, last_ratio):
#     """ Modify the input of EQ6 with different fluid/rock ratios.
#     Needs to specify the current ratio as input, as well as the highest ratio and the number of ratios in between. """
#     ratios = list(np.linspace(current_ratio, last_ratio, nb_ratios))

#     return ratios, current_ratio


# def create_inputs_EQ6(ratios, initial_ratio, path_folder_EQ6):
#     """ Modify the input file to change the number of moles of each mineral.
#     Creates n inputs for EQ6. """
#     j = 0
#     n = []
#     for i in ratios:
#         n.append(j)
#         multi_fac = initial_ratio / i
#         file_EQ6_in = open('input_temp', 'r')
#         file_EQ6_out = open('input_' + str(j), 'w+')
#         for line in file_EQ6_in:
#             if 'morr=' in line:
#                 line = line.strip()
#                 columns = line.split(' ')
#                 mole_float = float(columns[6])
#                 new_mole = mole_float * multi_fac
#                 str_new_mole = "%.2f" % (new_mole)
#                 columns[6] = str_new_mole
#                 columns_new = str('      ') + ' '.join(columns) + str('\n')
#                 file_EQ6_out.write(columns_new)
#             else:
#                 file_EQ6_out.write(line)
#         file_EQ6_in.close()
#         file_EQ6_out.close()
#         j += 1

#     return n


# def run_EQ6(iterations, path_folder_EQ6):
#     """ Iterates through EQ6 inputs with differrent fluid/rock ratios """
#     for i in iterations:
#         os.system("mv input_" + str(i) + " input")
#         os.system("./EQ6")
#         if os.path.exists("./EQ6_outputs") == False:
#             os.system("mkdir EQ6_outputs")
#         os.system("mv input EQ6_outputs/input_" + str(i))
#         os.system("mv output EQ6_outputs/output_" + str(i))
#         os.system("mv pickup EQ6_outputs/pickup_" + str(i))
#         os.system("mv tab EQ6_outputs/tab_" + str(i))
#         os.system("mv tabx EQ6_outputs/tabx_" + str(i))
#     os.system("mv input_temp input")


def computeisotopic(path_EQ6, d13C):

    d13C_fluid = d13C[0]

    # Check how many minerals
    if len(d13C) == 1:
        nb_min = 0
    elif len(d13C) == 2:
        nb_min = 1
    elif len(d13C) == 3:
        nb_min = 2

    # Reads the fractionation factors database
    Factors = pd.read_csv('Fractionations_factors.csv')

    # Reads the aqueous species database
    MolalitiesAqueous = pd.read_csv(
        path_EQ6 + '/Aqueous_species_conc.csv')

    MolalitiesAqueousRun = pd.read_csv(
        path_EQ6 + '/Aqueous_species_conc.csv')

    MolalitesCO2 = MolalitiesAqueous['CO2(AQ)'].values

    # Remove all non C species
    col_keep = []
    for m in MolalitiesAqueous.columns:
        for i in Factors['Aqueous species']:
            if i == m:
                col_keep.append(m)
    col_keep = list(dict.fromkeys(col_keep))
    col_keep.append('CO2(AQ)')
    col_keep.append('Run #')
    MolalitiesAqueous = MolalitiesAqueous[col_keep]

    # Remove all non C species
    col_keep = []
    for m in MolalitiesAqueousRun.columns:
        for i in Factors['Aqueous species']:
            if i == m:
                col_keep.append(m)
    col_keep = list(dict.fromkeys(col_keep))
    MolalitiesAqueousRun = MolalitiesAqueousRun[col_keep]

    Frac = []
    for i in MolalitiesAqueousRun.columns:
        FactorSpecies = Factors[Factors['Aqueous species'].astype(
            str).str.contains(i, regex=False)]
        Frac.append(fractionation(723, FactorSpecies.Ap, FactorSpecies.A,
                                  FactorSpecies.B, FactorSpecies.C))
    Fract = np.asarray(Frac)
    Fractionat = []
    for i in range(len(Fract)):
        Fractionat.append(float(Fract[i]))

    Factors = pd.DataFrame(
        {'Aqueous species': MolalitiesAqueousRun.columns, 'Frac. factor': Fractionat})

    IsotopicData = []
    for i in range(np.max(MolalitiesAqueous['Run #'])+1):
        Run_i = MolalitiesAqueous[MolalitiesAqueous['Run #'] == i]

        for j in range(len(Run_i)):
            Molalites = []
            for k in Factors['Aqueous species']:
                Molalites.append(10**(Run_i[k].iloc[j]))
            n_C_tot = np.sum(Molalites) + \
                10**(Run_i['CO2(AQ)'].iloc[j])
            MolarFractions = []
            for k in Factors['Aqueous species']:
                MolarFractions.append(
                    10**(Run_i[k].iloc[j])/n_C_tot)

            # Compute d13C CO2
            FractionationFactors = Factors['Frac. factor'].values
            Multipliers = np.asarray(MolarFractions) * \
                np.asarray(FractionationFactors)
            d13C_CO2 = d13C_fluid - np.sum(Multipliers)
            for k in range(len(Factors['Aqueous species'])):
                d13C = d13C_CO2 + Factors['Frac. factor'].iloc[k]
                Run_i[MolalitiesAqueousRun.columns[k]].iloc[j] = d13C
                Run_i['CO2(AQ)'].iloc[j] = d13C_CO2
        IsotopicData.append(Run_i)

    IsotopicDataAll = pd.concat(IsotopicData)
    IsotopicDataAll.to_csv('Isotopic_Data.csv', index=False)


if __name__ == '__main__':
    computeisotopic(
        '/Users/guillaumesiron/Python_scripts/EQ3-6/EQ6run/EQ6_outputs_high_res_FR10_Cl001', [0])
