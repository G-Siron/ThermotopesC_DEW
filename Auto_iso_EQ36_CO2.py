import numpy as np
import os
import pandas as pd
from tqdm import tqdm


def fractionation(T_K, Ap, A, B, C):
    Frac_factor = Ap * (10**8/T_K**3)+A * (10**6/T_K**2)+B * (10**3/T_K)+C
    return Frac_factor


def computeisotopic(path_EQ6, d13C, temperature):

    d13C_fluid = d13C[0]

    # Check how many minerals
    if len(d13C) == 1:
        nb_min = 0
    elif len(d13C) == 2:
        nb_min = 1
    elif len(d13C) == 3:
        nb_min = 2

    # Reads the fractionation factors database
    Factors = pd.read_csv('/Users/guillaumesiron/Documents/Python_scripts/Run_isotopes_DEW/Fractionations_factors_CO2_new.csv')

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
    if len(MolalitiesAqueous.columns) == 2:
        # If only one aqueous phase, here CO2, populate the DataFrame with only the fluid composition, otherwise proceed
        IsotopicDataAll = pd.DataFrame({'Run #': MolalitiesAqueous['Run #'], 'CO2(AQ)' : np.ones(len(MolalitiesAqueous))*d13C[0]})
        IsotopicDataAll.to_csv(path_EQ6 + '/Isotopic_Data.csv', index=False)
    else:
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
            Frac.append(fractionation(temperature, FactorSpecies.Ap, FactorSpecies.A,
                                    FactorSpecies.B, FactorSpecies.C))
        Fract = np.asarray(Frac)
        Fractionat = []
        for i in range(len(Fract)):
            Fractionat.append(float(Fract[i]))

        Factors = pd.DataFrame(
            {'Aqueous species': MolalitiesAqueousRun.columns, 'Frac. factor': Fractionat})
        print(Factors)

        IsotopicData = []
        for i in tqdm(range(861)):
            Run_i = MolalitiesAqueous[MolalitiesAqueous['Run #'] == i]

            for j in range(len(Run_i)):
                ## For Antoine: Here is where the update of fluid composition when mineral dissolve or precipitate
                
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
                d13C_CO2 = d13C_fluid + np.sum(Multipliers)
                for k in range(len(Factors['Aqueous species'])):
                    d13C = d13C_CO2 - Factors['Frac. factor'].iloc[k]
                    Run_i[MolalitiesAqueousRun.columns[k]].iloc[j] = d13C
                    Run_i['CO2(AQ)'].iloc[j] = d13C_CO2
            IsotopicData.append(Run_i)

        IsotopicDataAll = pd.concat(IsotopicData)
        IsotopicDataAll.to_csv(path_EQ6 + '/Isotopic_Data.csv', index=False)


if __name__ == '__main__':
    pathfolder = '/Users/guillaumesiron/Documents/Research/Postdoc_UniBo/Computations_EQ36/Computations_data'
    path_folder_EQ6_outputs = pathfolder + '/56_10kbar_500C_H2CO3_logzimax19/DMM/FR1'
    computeisotopic(
        path_folder_EQ6_outputs, [0], 773)
