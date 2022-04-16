import pandas as pd
import numpy as np
import eq6_output


def get_tab(path_EQ6_tab, path_EQ6_output):
	output = eq6_output.eq6output(path_EQ6_tab, path_EQ6_output)
	destroyed = output.destroyed_reactants
	solid_sol = output.solid_solutions
	product = output.minerals

	destroyed = destroyed.drop(['time, d'], axis=1)
	destroyed = destroyed.drop(['log days'], axis=1)
	for i in range(len(destroyed.columns)):
		for j in range(len(destroyed)):
			destroyed.iat[j,i] = np.exp(2.3025850929940500*destroyed.iat[j,i])

	for i in range(len(product.columns)):
		for j in range(len(product)):
			product.iat[j,i] = np.exp(2.3025850929940500*product.iat[j,i])

	return destroyed, product, solid_sol


def EQ6_input_data(path_EQ6_input):
# def EQ6_input_data(path_folder_EQ6):
	""" Get:
	- the number of minerals, nb_min
	- the name of the solid solutions, solid_sol
	- the moles of minerals, moles
	- the name of the end'members for solid solutions and their respective solid solution 
	- the proportions of the end'members inside each solid solutions

	Returns a pandas DataFrame with all these informations"""

	text_input = []
	minerals = []
	nb_min = []
	solid_sol = []
	pure = []
	moles = []
	line_SS = []
	line_SS_end = []
	input_eq6 = open(path_EQ6_input, 'r')
	for num, line in enumerate(input_eq6, 1):
		text_input.append(line)
		if 'endit.' in line:
			line_SS_end.append(num)
		elif 'reactant=' in line:
			minerals.append(line.split(' ')[3].strip('\n'))
		elif 'morr=' in line:
			moles.append(float(line.split(' ')[12]))

	Input = pd.DataFrame({'Minerals' : minerals, 'Moles' : moles})


	for i in range(len(text_input)):
		if 'nrct=' in text_input[i]:
			nb_min.append(text_input[i].split(' ')[8])
		elif 'reactant=' in text_input[i]:
			if '(SS)' in text_input[i]:
				solid_sol.append(text_input[i].split(' ')[3].strip('\n'))
				line_SS.append(i)
			else:
				pure.append(text_input[i].split(' ')[3].strip('\n'))

	# Get the lines where end-members of solid solutions are
	line_end_members = []
	for i in range(len(solid_sol)):
		line_end_members.append(list(range(line_SS[i]+3,line_SS_end[i+1]-1)))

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
	df = pd.DataFrame({'Minerals' : minerals, 'End-member' : phases, 'Proportions' : prop})

	# create a new column to df to store the moles of each solid solution read in the input file
	Single_min = []
	for i in range(len(Input['Minerals'])):
		name = Input['Minerals'].iloc[i]
		mineral = df[df['Minerals'].astype(str).str.contains(name, regex=False)]
		mineral['Input_moles'] = Input.loc[i, 'Moles']
		Single_min.append(mineral)

	data_input = pd.concat(Single_min)

	return data_input

def compute_reactants(data, delta):
	""" Compute the actual moles for each reactant, i.e., the initial moles from the input file minus the moles destroyed"""

	for i in delta.columns:
		Mineral = data[data['Minerals'].astype(str).str.contains(i, regex=False)]
		for j in range(len(delta)):
			delta[i].iloc[j] = Mineral['Input_moles'].iloc[0] - delta[i].iloc[j]

	return delta


def EQ6_lines_output(path_EQ6_output):
# def EQ6_output_data(data, path_folder_EQ6):
	""" Reads the test output to get the moles, grams and volume for each end-member or minerals"""

	# Store the all output file in a list and then determine where the grand summary of phases is
	text_output = []
	line_start_product = []
	line_stop_product = []
	line_start_summary = []
	line_stop_summary = []
	lookup = 'activity ratios of cations'
	lookup_summary = 'grand summary'
	lookup_end = 'mass, grams'
	output_eq6 = open(path_EQ6_output, 'r')
	for num, line in enumerate(output_eq6, 0):
		text_output.append(line)
		if lookup in line:
			line_start_product.append(num)
		elif lookup_summary in line:
			line_stop_product.append(num)
			line_start_summary.append(num)
		elif lookup_end in line:
			line_stop_summary.append(num)

	return line_start_product, line_stop_product, line_start_summary, line_stop_summary, text_output

def EQ6_input_summary(data_reactants, Summary):

	# Get the moles, grams and volume cc informations for each end-members and pure minerals
	name = []
	mol = []
	gram = []
	volume = []
	end_members = data_reactants['End-member']
	for i in range(len(end_members)):
		for j in Summary:
			if end_members[i] in j:
				name.append(j.strip()[0:25].strip(' '))
				mol.append(float(j.strip()[39:50]))
				gram.append(float(j.strip()[54:65]))
				volume.append(float(j.strip()[69:80]))


	# Reset the index to match the order of the output moles, grams, volume cc
	data_reactants = data_reactants.set_index('End-member').loc[name].reset_index()

	# Add the columns moles, grams, volume cc to the dataframe
	data_reactants = data_reactants.assign(moles=mol)
	data_reactants = data_reactants.assign(grams=gram)
	data_reactants = data_reactants.assign(volumes=volume)

	return data_reactants

def EQ6_product_summary(product_moles, Summary):

	mineral = []
	name = []
	mol = []
	gram = []
	volume = []
	for i in product_moles.columns:
		if '(SS)' in i:
			for j in range(len(Summary)):
				if i in Summary[j]:
					for k in range(1,3):
						if j+k <= len(Summary):
							mineral.append(Summary[j].strip()[0:25].strip(' '))
							name.append(Summary[j+k].strip()[0:25].strip(' '))
							mol.append(float(Summary[j+k].strip()[39:50]))
							gram.append(float(Summary[j+k].strip()[54:65]))
							volume.append(float(Summary[j+k].strip()[69:80]))
		else:
			for j in range(len(Summary)):
				if i in Summary[j]:
					mineral.append(Summary[j].strip()[0:25].strip(' '))
					name.append(Summary[j].strip()[0:25].strip(' '))
					mol.append(float(Summary[j].strip()[39:50]))
					gram.append(float(Summary[j].strip()[54:65]))
					volume.append(float(Summary[j].strip()[69:80]))

	# Add the columns moles, grams, volume cc to the dataframe
	data_products = pd.DataFrame({'End-member' : name, 'Minerals' : mineral, 'moles': mol, 'grams' : gram, 'volumes' : volume})

	return data_products

def FR_calculator(data, FR_ratio):
	""" Compute either the volume percent of each mineral (mode=1)
	or the moles to use as input for EQ6 (mode=2).
	It requires the panda dataframe with:
	- mineral names
	- end-member names
	- end-member proportions
	- moles, grams, volume cc from EQ6 output at P,T
	- fluid-rock ratio

	Returns a dataframe with the names of the minerals and their vol%"""

	# Compute molar weights and molar volumes for each end-member or pure mineral
	molar_weight = data['grams']/data['moles']
	molar_volume = data['volumes']/data['moles']
	data = data.assign(molar_weight=molar_weight)
	data = data.assign(molar_volume=molar_volume)

	# Compute the moles per given mass of solid solutions and pure minerals from their end-member proportions
	solid_solutions = data['Minerals']
	solid_solutions = solid_solutions.drop_duplicates()
	Volume = []
	for i in solid_solutions:
		mineral = data[data['Minerals'].astype(str).str.contains(i, regex=False)]
		molar_weight_prop = []
		molar_volume_prop = []
		for j in range(len(mineral['Minerals'])):
			molar_weight_prop.append(mineral['molar_weight'].iloc[j] * float(mineral['Proportions'].iloc[j]))
			molar_volume_prop.append(mineral['molar_volume'].iloc[j] * float(mineral['Proportions'].iloc[j]))
		molar_weight_SS = np.sum(molar_weight_prop)
		molar_volume_SS = np.sum(molar_volume_prop)
		Moles_mass = 1000 / FR_ratio / molar_weight_SS
		Moles = mineral['Input_moles'].iloc[0]
		Mass_percent = Moles / Moles_mass
		Volume.append(Mass_percent * molar_volume_SS / (FR_ratio * 1000 * molar_weight_SS))
	Volume_tot = np.sum(Volume)
	Vol_percent = []
	for i in range(len(Volume)):
		Vol_percent.append(Volume[i] / Volume_tot)
	new_data = pd.DataFrame({'Minerals' : solid_solutions, 'Vol%' : Vol_percent})

	return new_data

def Mode(path_EQ6_input, path_EQ6_tab, path_EQ6_output, FR_ratio):

	# Get the data from the eq6 input file
	Input_data = EQ6_input_data(path_EQ6_input)

	# Get the moles detroyed, the mole product and the solid solution proporitons from eq6_ouput file
	delta_moles, product_moles, SS_tot = get_tab(path_EQ6_tab, path_EQ6_output)

	# Compute the moles of reactants
	reactants_moles = compute_reactants(Input_data, delta_moles)

	# Get the names of all minerals stable at some point
	# min_names = get_mineral_names(delta_moles, product_moles)

	# Get the lines for the start and end of each product summary section, plus store the output as a list (of lines)
	line_start, line_stop, line_start1, line_stop1, text_output = EQ6_lines_output(path_EQ6_output)

	# Get the moles, grams, volume cc for the reactants from the eq6 output file produced
	Summary_reactant = text_output[line_start1[0]+3:line_stop1[0]-4]
	data_reactants = EQ6_input_summary(Input_data, Summary_reactant)

	# Iteration for each logzi to get the modes
	mode = []
	for i in range(len(line_start)):
		# Put the actual moles for the reactants for each logzi
		data_reactants_names = data_reactants['Minerals']
		data_reactants_names = data_reactants_names.drop_duplicates()
		reactants_moles_logzi = []
		for j in data_reactants_names:
			mineral = data_reactants[data_reactants['Minerals'].astype(str).str.contains(j, regex=False)]
			if len(mineral) == 1:
				reactants_moles_logzi.append(reactants_moles[j].iloc[i])
			else:
				for k in range(len(mineral)):
					reactants_moles_logzi.append(reactants_moles[j].iloc[i])
		data_reactants['Input_moles'] = reactants_moles_logzi

		# Get the moles, grams, volume cc for the products
		logzi = reactants_moles.index[i]
		Summary_product = text_output[line_start[i]+3:line_stop[i]-2]
		data_products = EQ6_product_summary(product_moles, Summary_product)
		if data_products.empty == False:
			data_products_names = data_products['Minerals']
			data_products_names = data_products_names.drop_duplicates()
			products_moles_logzi = []
			solid_solution_prop = []
			for j in data_products_names:
				mineral = data_products[data_products['Minerals'].astype(str).str.contains(j, regex=False)]
				if '(SS)' in j:
					for k in range(len(mineral)):
						End_member_name = mineral['End-member'].iloc[k]
						products_moles_logzi.append(product_moles.at[logzi,j])
						solid_solution_prop.append(SS_tot.at[logzi,End_member_name])
				else:
					products_moles_logzi.append(product_moles.at[logzi,j])
					pure_phase_prop = 1
					solid_solution_prop.append(pure_phase_prop)
			data_products['Input_moles'] = products_moles_logzi
			data_products['Proportions'] = solid_solution_prop

		data_reactants_2 = data_reactants.copy()
		for n in range(len(data_reactants_2)):
			data_reactants_2['Minerals'].iloc[n] = str(data_reactants_2['Minerals'].iloc[n]) + ' reac.'
		data_products_2 = data_products.copy()
		for m in range(len(data_products_2)):
			data_products_2['Minerals'].iloc[m] = str(data_products_2['Minerals'].iloc[m]) + ' prod.'

		data = pd.concat([data_reactants_2, data_products_2], ignore_index=True)

		# Compute the vol% usinf the F-R calculator
		vol_comp = FR_calculator(data, FR_ratio)
		vol_comp['logzi'] = logzi * np.ones(len(vol_comp))

		# Pivot the table
		vol_comp.reset_index(inplace=True)
		mode.append(vol_comp.pivot(index='logzi', columns='Minerals', values='Vol%'))
		print(vol_comp)

	result = pd.concat(mode)
	
	return result
