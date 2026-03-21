import numpy as np
import pandas as pd
# import itertools
import os


def run_EQ3(path_folder_EQ3):
    """ Run EQ3 from the folder EQ3run """
    os.chdir(path_folder_EQ3)  # Set EQ3 folder as working directory
    os.system("./EQ3")  # Run EQ3


def read_EQ3_output():
    """ Read EQ3 pickup file to copy the output part (sepciation) """
    file_EQ3 = open('pickup', 'r')
    output_EQ3 = []
    for num, line in enumerate(file_EQ3, 1):
        output_EQ3.append(line)

    return output_EQ3


def modify_EQ6_input(path_folder_EQ6, EQ3_fluid):
    """ Modify the end of an already existing input file to change the speciation of the interacting fluid from EQ3 """
    os.chdir(path_folder_EQ6)   # Set EQ6 folder as working directory

    """ Locate the part to delete """
    input_EQ6 = []
    lookup_pickup = '* pickup file written by eq3nr'
    file_EQ6 = open('input', 'r')
    for num, line in enumerate(file_EQ6, 1):
        input_EQ6.append(line)
        if lookup_pickup in line:
            num1 = num
    input_rm = input_EQ6[num1:]
    file_EQ6.close()

    """ Remove the part to delete """
    fin = open('input')
    fout = open('input_temp', "w+")
    for num, line in enumerate(fin, 0):
        if num >= num1:
            for str_line in input_rm:
                line = line.replace(str_line, "")
        fout.write(line)
    fout.close()
    fin.close()

    """ Write the last part of pickup file from EQ3 at the end of EQ6 input """
    with open('input_temp', 'a') as new_file:
        for i in range(len(EQ3_fluid)):
            new_file.write(EQ3_fluid[i])
    new_file.close()


def EQ6_input_data():
    """ Get:
    - the number of minerals, nb_min
    - the name of the solid solutions, solid_sol
    - the moles of minerals, moles
    - the name of the end-members for solid solutions and their respective solid solution 
    - the proportions of the end-members inside each solid solutions

    Returns a pandas DataFrame with all these informations"""

    text_input = []
    num_special = []
    minerals = []
    nb_min = []
    solid_sol = []
    pure = []
    moles = []
    line_SS = []
    line_SS_end = []
    input_eq6 = open('input', 'r')
    for num, line in enumerate(input_eq6, 1):
        text_input.append(line)
        if 'endit.' in line:
            line_SS_end.append(num)
        elif 'reactant=' in line:
            if 'SPECIAL' in line:
                num_special = num+2
            else:
                minerals.append(line.split(' ')[3].strip('\n'))
        elif 'morr=' in line:
            if num == num_special:
                pass
            else:
                moles.append(float(line.split(' ')[12]))

    Input = pd.DataFrame({'Minerals': minerals, 'Moles': moles})

    for i in range(len(text_input)):
        if 'nrct=' in text_input[i]:
            nb_min.append(text_input[i].split(' ')[8])
        elif 'reactant=' in text_input[i]:
            if '(SS)' in text_input[i]:
                solid_sol.append(text_input[i].split(' ')[3].strip('\n'))
                line_SS.append(i)
            else:
                if 'SPECIAL' in text_input[i]:
                    pass
                else:
                    pure.append(text_input[i].split(' ')[3].strip('\n'))

    # Get the lines where end-members of solid solutions are
    line_end_members = []
    for i in range(len(solid_sol)):
        line_end_members.append(list(range(line_SS[i]+3, line_SS_end[i+1]-1)))

    # Get the end-members names and proportions and to which solid solutions they belong
    end_members_names = []
    end_members_prop = []
    solid_solution_names = []
    for i in range(len(solid_sol)):
        for j in line_end_members[i]:
            end_members_names.append(text_input[j].split(' ')[3])
            end_members_prop.append(text_input[j].strip()[27:31])
            solid_solution_names.append(solid_sol[i].strip('\n'))

    # Create the dataframe with all informations about the minerals
    phases = end_members_names + pure
    prop_pure = np.ones(len(pure))
    array1 = np.array(end_members_prop)
    array2 = np.array(prop_pure)
    prop = np.concatenate((array1, array2.T))
    minerals = solid_solution_names + pure
    df = pd.DataFrame(
        {'Minerals': minerals, 'End-member': phases, 'Proportions': prop})

    # create a new column to df to store the moles of each solid solution read in the input file
    Single_min = []
    for i in range(len(Input['Minerals'])):
        name = Input['Minerals'].iloc[i]
        mineral = df[df['Minerals'].astype(
            str).str.contains(name, regex=False)]
        mineral['Input_moles'] = Input.loc[i, 'Moles']
        Single_min.append(mineral)

    data = pd.concat(Single_min)

    return data


def EQ6_output_data(data):
    """ Reads the test output to get the moles, grams and volume for each end-member or minerals"""

    # Store the all output file in a list and then determine where the grand summary of phases is
    text_output = []
    line_start = []
    line_stop = []
    lookup = 'grand summary'
    lookup_end = 'mass, grams'
    output_eq6 = open('output', 'r')
    for num, line in enumerate(output_eq6, 1):
        text_output.append(line)
        if lookup in line:
            line_start.append(num)
        elif lookup_end in line:
            line_stop.append(num)

    # Get the moles, grams and volume cc informations for each end-members and pure minerals
    name = []
    mol = []
    gram = []
    volume = []
    end_members = data['End-member']
    Summary = text_output[line_start[0]+3:line_stop[0]-3]
    for i in range(len(end_members)):
        for j in Summary:
            if end_members[i] == j.strip()[0:25].strip(' '):
                name.append(j.strip()[0:25].strip(' '))
                mol.append(float(j.strip()[39:50]))
                gram.append(float(j.strip()[54:65]))
                volume.append(float(j.strip()[69:80]))

    # Reset the index to match the order of the output moles, grams, volume cc
    data = data.set_index('End-member').loc[name].reset_index()

    # Add the columns moles, grams, volume cc to the dataframe
    data = data.assign(moles=mol)
    data = data.assign(grams=gram)
    data = data.assign(volumes=volume)

    return data


def FR_calculator(data, FR_ratio, mode):
    """ Compute either the volume percent of each mineral (mode=1)
    or the moles to use as input for EQ6 (mode=2).
    It requires the panda dataframe with:
    - minerals
    - end-memebrs
    - end-member proportions
    - moles, grams, volume cc from EQ6 output at P,T
    - fluid-rock ratio
    - Moles from EQ6 input for mode 1
    - volume percent of minerals for mode 2

    Returns a dataframe with a column with the names of the solid solutions and a column:
    - Vol% for mode 1 that corresponds to the volume % for each solid solution
    - Moles for mode 2 that corresponds to the moles to enter in the EQ6 input for each solid solution"""

    # Compute molar weights and molar volumes for each end-member or pure mineral
    molar_weight = data['grams']/data['moles']
    molar_volume = data['volumes']/data['moles']
    data = data.assign(molar_weight=molar_weight)
    data = data.assign(molar_volume=molar_volume)

    # Compute the moles per given mass of solid solutions and pure minerals from their end-member proportions
    solid_solutions = data['Minerals']
    solid_solutions = solid_solutions.drop_duplicates()
    if mode == 1:
        Volume = []
    elif mode == 2:
        Mass = []
        Moles_mass_tot = []
    for i in solid_solutions:
        mineral = data[data['Minerals'].astype(
            str).str.contains(i, regex=False)]
        molar_weight_prop = []
        molar_volume_prop = []
        for j in range(len(mineral['Minerals'])):
            molar_weight_prop.append(
                mineral['molar_weight'].iloc[j] * float(mineral['Proportions'].iloc[j]))
            molar_volume_prop.append(
                mineral['molar_volume'].iloc[j] * float(mineral['Proportions'].iloc[j]))
        molar_weight_SS = np.sum(molar_weight_prop)
        molar_volume_SS = np.sum(molar_volume_prop)
        Moles_mass = 1000 / FR_ratio / molar_weight_SS
        if mode == 2:
            Moles_mass_tot.append(1000 / FR_ratio / molar_weight_SS)
        if mode == 1:
            Moles = mineral['Input_moles'].iloc[0]
            Mass_percent = Moles / Moles_mass
            Volume.append(Mass_percent * molar_volume_SS /
                          (FR_ratio * 1000 * molar_weight_SS))
        elif mode == 2:
            Vol_percent = (mineral['Vol%'].drop_duplicates()/100).values
            Mass.append(Vol_percent * molar_weight_SS *
                        FR_ratio * 1000 / molar_volume_SS)
    if mode == 1:
        Volume_tot = np.sum(Volume)
        Vol_percent = []
        for i in range(len(Volume)):
            Vol_percent.append(Volume[i] / Volume_tot)
        new_data = pd.DataFrame(
            {'Minerals': solid_solutions, 'Vol%': Vol_percent})
    elif mode == 2:
        Mass_tot = np.sum(Mass)
        Moles = []
        for i in range(len(Mass)):
            Mass_percent = float(Mass[i]) / Mass_tot
            Moles.append(Mass_percent * Moles_mass_tot[i])
        new_data = pd.DataFrame({'Minerals': solid_solutions, 'Moles': Moles})

    return new_data


def ternary_Vol_tot(data, list_minerals):
    """Use the ternary mineral names to compute the sum of their volume percentage.

    Return the total volume percentage of the three minerals as a number
    Return the other minerals and their volume percentages in a pandas DataFrame"""
    ternary_min = []
    for i in list_minerals:
        mineral = data[data['Minerals'].astype(
            str).str.contains(i, regex=False)]
        ternary_min.append(mineral['Vol%'])
    tot_min = np.sum(ternary_min)

    add_min_name = []
    add_min_vol = []
    for i in range(len(data)):
        if data['Minerals'].iloc[i] not in list_minerals:
            add_min_name.append(data['Minerals'].iloc[i])
            add_min_vol.append(100 * data['Vol%'].iloc[i])

    add_min = pd.DataFrame({'Minerals': add_min_name, 'Vol%': add_min_vol})

    return tot_min, add_min


def create_comp_EQ6(resolution, list_minerals):
    """ Creates the individual proportions of each end-members for each run 
    Takes as input the resolution, i.e., the number of individual points for the highest side of the triangle.
    Return the 3 x n (resolution) array of individual proportions for each end-members."""

    # Create a list with data in tuples of 3
    if resolution == 1:
        Initial = np.linspace(0, 100, 11)
        # runs = np.linspace(0, 65, 66)
    elif resolution == 2:
        Initial = np.linspace(0, 100, 21)
        # runs = np.linspace(0, 230, 231)
    elif resolution == 3:
        Initial = np.linspace(0, 100, 41)
        # runs = np.linspace(0, 860, 861)
    elif resolution == 4:
        Initial = np.linspace(0, 100, 101)
    A = []
    B = []
    C = []
    for i in range(len(Initial)):
        for j in range(len(Initial)):
            Ci = Initial[i]
            Ai = Initial[j]
            Bi = 100 - Initial[i] - Initial[j]
            if Bi >= 0:
                A.append(Ai)
                B.append(Bi)
                C.append(Ci)

    # Creates a panda dataframe with each row being a run #
    runs = np.linspace(0, len(A)-1, len(A))
    proportions = pd.DataFrame(
        {'Run #': runs, list_minerals[0]: A, list_minerals[1]: B, list_minerals[2]: C})

    return proportions


def actual_comp_EQ6(proportions, vol_tot, add_min):
    """ Multiply the three minerals by the total volume percent they actually represent, then add the other minerals

    Return a pandas DataFrame with the actual volume percentages of all minerals for each runs"""

    # Creates an empty DataFrame to store the new proportions
    actual_prop = pd.DataFrame({'Run #': proportions['Run #']})

    # Creates the actual proportions for the three minerals of the ternary
    for i in proportions.columns[1:]:
        new_proportions = proportions[i] * vol_tot
        actual_prop = actual_prop.assign(Prop=new_proportions)
        actual_prop = actual_prop.rename(columns={'Prop': i})

    # Adds to the pandas DataFrame the volumes % values for the minerals that are not the three minerals of the ternary
    for i in range(len(add_min)):
        Vector_add_min = add_min['Vol%'].iloc[i] * np.ones(len(actual_prop))
        actual_prop = actual_prop.assign(Add_min=Vector_add_min)
        actual_prop = actual_prop.rename(
            columns={'Add_min': add_min['Minerals'].iloc[i]})

    return actual_prop


def create_inputs_EQ6(ternary_pts):
    """ Modify the input file to change the number of moles of each mineral.
    Creates n inputs for EQ6. """

    file_EQ6_in = open('input_temp', 'r')
    input_EQ6 = []
    for num, line in enumerate(file_EQ6_in, 0):
        input_EQ6.append(line)

    lines_moles = []
    for i in range(len(input_EQ6)):
        for j in range(len(ternary_pts['Minerals'])):
            if ternary_pts['Minerals'].iloc[j] in input_EQ6[i]:
                line = input_EQ6[i+2].strip()
                columns = line.split(' ')
                str_new_mole = "%.3f" % (ternary_pts['Moles'].iloc[j])
                columns[6] = str_new_mole
                columns_new = str('      ') + ' '.join(columns) + str('\n')
                lines_moles.append(columns_new)

    file_EQ6_out = open('input', 'w+')
    j = 0
    for i in range(len(input_EQ6)):
        if 'morr=' in input_EQ6[i]:
            if 'SPECIAL' in input_EQ6[i-2]:
                file_EQ6_out.write(input_EQ6[i])
            else:
                file_EQ6_out.write(lines_moles[j])
                j += 1
        else:
            file_EQ6_out.write(input_EQ6[i])
    file_EQ6_out.close()


def Run_EQ6(nb_comp):
    """ Iterates through EQ6 inputs with different fluid/rock ratios """
    for i in nb_comp:
        os.system("mv input_" + str(i) + " input")
        os.system("./EQ6")
        if os.path.exists("./EQ6_outputs") == False:
            os.system("mkdir EQ6_outputs")
        os.system("mv input EQ6_outputs/input_" + str(i))
        os.system("mv output EQ6_outputs/output_" + str(i))
        os.system("mv pickup EQ6_outputs/pickup_" + str(i))
        os.system("mv tab EQ6_outputs/tab_" + str(i))
        os.system("mv tabx EQ6_outputs/tabx_" + str(i))
    os.system("mv input_temp input")


def Run_batches(path_EQ3, path_EQ6, resolution, F_R_ratio, minerals):
    """ Main function that connect all functions and return a .csv file 
    with the proportions of the three reactants """

    # Run EQ3 in the correct folder
    run_EQ3(path_EQ3)

    # Read the EQ3 pickup file and store its content
    EQ3_comp = read_EQ3_output()

    # Create the new EQ6 input with the fluid composition from EQ3 pickup
    modify_EQ6_input(path_EQ6, EQ3_comp)

    # Get the data from the eq6 input file
    Data = EQ6_input_data()

    # Run EQ6 once to create the output file
    os.system("./EQ6")

    # Get the moles, grams, volume cc from the eq6 output file produced
    Data_2 = EQ6_output_data(Data)

    # Compute the volume percentage for each mineral
    Data_3 = FR_calculator(Data_2, FR_ratio=F_R_ratio, mode=1)

    # Get the total volume percent for the 3 minerals used for the ternary diagram
    tot_min, add_min = ternary_Vol_tot(Data_3, minerals)

    # Create the different volume percentage for the mineral of the ternary, sum=100%
    Proportions = create_comp_EQ6(resolution, minerals)

    # Compute the actual volume percentage for the mineral of the ternary
    Actual_prop = actual_comp_EQ6(Proportions, tot_min, add_min)

    # Create DataFrame to store the moles of reactants
    Moles_reactants = pd.DataFrame(0, index=np.arange(len(Proportions)), columns=Data_3['Minerals'])

    # Compute the moles from the volume percentage for each run
    iterations = range(len(Actual_prop))
    for i in range(len(Actual_prop)):
        Single_min = []
        for j in Actual_prop.columns:
            # mineral = Data_2[Data_2['Minerals'].astype(str).str.contains(Actual_prop.columns[j], regex=False)]
            mineral = Data_2[Data_2['Minerals'].astype(
                str).str.contains(j, regex=False)]
            mineral['Vol%'] = Actual_prop[j].iloc[i]
            # mineral['Vol%'] = Actual_prop.loc[i,j]
            Single_min.append(mineral)
            Data_final = pd.concat(Single_min)
        Data_4 = FR_calculator(Data_final, FR_ratio=F_R_ratio, mode=2)
        for n in range(len(Moles_reactants.columns)):
            Moles_reactants[Moles_reactants.columns[n]].iloc[i] = Data_4['Moles'].iloc[n]
        create_inputs_EQ6(Data_4)
        os.system("mv input input_" + str(i))

    Run_EQ6(iterations)
    Proportions.to_csv('EQ6_outputs/List_proportions.csv', index=False)
    Moles_reactants['Run #'] = Proportions['Run #']
    Moles_reactants.to_csv('EQ6_outputs/Input_moles.csv', index=False)
