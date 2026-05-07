import numpy as np
import os
import pandas as pd
from tqdm import tqdm


def fractionation(T, Ap, A, B, C):
    T_K = float(T) + 273
    Frac_factor = Ap * (10**8/T_K**3)+A * (10**6/T_K**2)+B * (10**3/T_K)+C
    return Frac_factor

# d13C_input=[0,("CALCITE(SS)",-2),("ARAGONITE",-2)]

def computeisotopic(path_EQ6, d13C_input, temperature):
    TOC_List=["GRAPHITE","DIAMOND"]
    d13C_fluid = d13C_input[0]
    
    d13C_mineral_input = pd.DataFrame()
    for m in range(len(d13C_input[1:])):
        d13C_mineral_input.at[0,d13C_input[1:][m][0]] = d13C_input[1:][m][1]
    
    # Reads the fractionation factors database 
    # Factors = pd.read_csv('/Users/guillaumesiron/Documents/Python_scripts/Run_isotopes_DEW/Fractionations_factors_CO2_new.csv')
    Factors = pd.read_csv('/Users/guillaumesiron/Documents/Python_scripts/ThermotopesC_DEW/Fractionations_factors_CO2.csv')
    FactorsMinerals = pd.read_csv('/Users/guillaumesiron/Documents/Python_scripts/ThermotopesC_DEW/Fractionations_factors_Minerals_CO2.csv')
    
    # Reads the aqueous species database
    MolalitiesAqueous = pd.read_csv(
        path_EQ6 + '/Aqueous_species_conc.csv')

    MolalitiesAqueousRun = pd.read_csv(
        path_EQ6 + '/Aqueous_species_conc.csv')
    
    Input_Moles = pd.read_csv(
        path_EQ6 + '/Input_moles.csv')
    
    Moles_Reactants = pd.read_csv(
        path_EQ6 + '/Moles_reactants.csv')
    
    Moles_Products = pd.read_csv(
        path_EQ6 + '/Moles_products.csv')

    # Formatting inputs
    # Remove all non C species
    col_keep = []
    for m in MolalitiesAqueous.columns:
        for i in Factors['Aqueous species']:
            if i == m:
                col_keep.append(m)
    col_keep = list(dict.fromkeys(col_keep))
    col_keep.append('CO2(AQ)')
    col_keep.append('Run #')
    col_keep.append('log zi')
    MolalitiesAqueous = MolalitiesAqueous[col_keep]
        
    
    # Remove all non C mineral species
    col_keep2= []
    for m in Moles_Reactants.columns:
        for k in FactorsMinerals['Species']:
            if k == m:
                col_keep2.append(m)
    col_keep2 = list(dict.fromkeys(col_keep2))
    col_keep2.append('Run #')
    col_keep2.append('log zi')
    Moles_Reactants = Moles_Reactants[col_keep2]
    
    col_keep2= []
    for m in Input_Moles.columns:
        for k in FactorsMinerals['Species']:
            if k == m:
                col_keep2.append(m)
    col_keep2 = list(dict.fromkeys(col_keep2))
    col_keep2.append('Run #')
    Input_Moles = Input_Moles[col_keep2]
    
            
    col_keep2= []
    for m in Moles_Products.columns:
        for k in FactorsMinerals['Species']:
            if k == m:
                col_keep2.append(m)
    col_keep2 = list(dict.fromkeys(col_keep2))
    col_keep2.append('Run #')
    col_keep2.append('log zi')
    Moles_Products = Moles_Products[col_keep2]
    
    
    
    if len(MolalitiesAqueous.columns) == 2:
        # If only one aqueous phase, here CO2, populate the DataFrame with only the fluid composition, otherwise proceed
        IsotopicDataAll = pd.DataFrame({'Run #': MolalitiesAqueous['Run #'], 'CO2(AQ)' : np.ones(len(MolalitiesAqueous))*d13C_fluid})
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
        
        # Get fractionation factor at T for aqueous species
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
        
        # Get fractionation factor at T for minerals species
        Frac = []
        Mole_Mineral = Moles_Products.drop(columns=['Run #','log zi'])
        for i in Mole_Mineral.columns:
            FactorSpecies = FactorsMinerals[FactorsMinerals['Species'].astype(
                str).str.contains(i, regex=False)]
            Frac.append(fractionation(temperature, FactorSpecies.Ap, FactorSpecies.A,
                                    FactorSpecies.B, FactorSpecies.C))
        Fract = np.asarray(Frac)
        Fractionat = []
        for i in range(len(Fract)):
            Fractionat.append(float(Fract[i]))

        FactorsMinerals = pd.DataFrame(
            {'Species': Mole_Mineral.columns, 'Frac. factor': Fractionat})
        FractionationFactors = Factors['Frac. factor'].values
        
        # Loop for each run
        IsotopicData = []
        for i in tqdm(range(861)):
            Run_i = MolalitiesAqueous[MolalitiesAqueous['Run #'] == i]
            Run2_i = Moles_Reactants[Moles_Reactants['Run #'] == i]
            Run3_i = Moles_Products[Moles_Products['Run #'] == i]
            Run2_i = Run2_i.dropna(axis=1, how='all')
            Run3_i = Run3_i.dropna(axis=1, how='all')
            #Get initial mol of mineral species
            MolalitesMineralsini = Input_Moles[Input_Moles['Run #'] == i]            
            MolalitesMineralsini = MolalitesMineralsini.drop(columns='Run #')
            
            # Initial mol in fluid
            Molalites = []
            for k in Factors['Aqueous species']:
                Molalites.append(10**(Run_i[k].iloc[0]))                                                    
            n_C_fluid_ini = np.sum(Molalites) + \
                10**(Run_i['CO2(AQ)'].iloc[0]) 
            
            n_C_tot_ini=n_C_fluid_ini+np.sum(MolalitesMineralsini)[0]
            
            Bilan=  pd.DataFrame()
            
            # Loop for each log zi
            for j in range(len(Run_i)):
                logzi=round(Run_i['log zi'].iloc[j],4)
                if any(Run3_i['log zi']==logzi)==True:
                    Product=True
                    j3=Run3_i.index.get_loc(Run3_i[Run3_i['log zi']==logzi].index[0])
                else:
                    Product=False
                
                Molalites = []
                for k in Factors['Aqueous species']:
                    Molalites.append(10**(Run_i[k].iloc[j]))
                                                        
                n_C_tot = np.sum(Molalites) + \
                    10**(Run_i['CO2(AQ)'].iloc[j])           
                
                MolarFractions = []
                for k in Molalites:
                    MolarFractions.append(k/n_C_tot)                
                    
                FractionationFactors = Factors['Frac. factor'].values #Compute fraction factor a conditions of individuals species
                
                #Mineral Dissolution 
                BilanRemaining=  pd.DataFrame(columns = ['Species','mol','d13C'])
                for k in range(len(FactorsMinerals['Species'])):
                    if FactorsMinerals['Species'][k] in Run2_i and np.isnan(Run2_i[FactorsMinerals['Species'][k]].iloc[j])==False:
                        RemainingMol=MolalitesMineralsini[FactorsMinerals['Species'][k]].iloc[0]-10**(Run2_i[FactorsMinerals['Species'][k]].iloc[j])
                        d13C_remaining = d13C_mineral_input[FactorsMinerals['Species'][k]].iloc[0]
                        BilanRemaining.loc[k]=[FactorsMinerals['Species'][k],RemainingMol,d13C_remaining]
                        Bilan.at[j,FactorsMinerals['Species'][k]+" Reac."]=d13C_remaining
                        Bilan.at[j,FactorsMinerals['Species'][k]+" Prod. + Reac."]=d13C_remaining
                        column_to_move = Bilan.pop(FactorsMinerals['Species'][k]+" Reac.")
                        Bilan.insert(len(Bilan.columns), FactorsMinerals['Species'][k]+" Reac.", column_to_move)
                        column_to_move = Bilan.pop(FactorsMinerals['Species'][k]+" Prod. + Reac.")
                        Bilan.insert(len(Bilan.columns), FactorsMinerals['Species'][k]+" Prod. + Reac.", column_to_move)
                
                
                d13C_Mobile = (d13C_fluid * n_C_fluid_ini + np.asarray(10**Run2_i.iloc[j,:-2]) * np.asarray(BilanRemaining["d13C"]))/(n_C_fluid_ini+np.sum(10**Run2_i.iloc[j,:-2]))
                
                MolalitesDF= np.transpose(pd.DataFrame(Molalites,Factors['Aqueous species']))
                
                
                # Add product to system
                if Product:
                    for k in FactorsMinerals['Species']:
                        if k in Run3_i and np.isnan(Run3_i[k].iloc[j3])==False:
                            Molalites.append(10**(Run3_i[k].iloc[j3]))
                            MolalitesDF.at[0,k]=10**(Run3_i[k].iloc[j3])
                            FractionationFactors = np.append(FractionationFactors,FactorsMinerals['Frac. factor'].iloc[FactorsMinerals.index.get_loc(FactorsMinerals[FactorsMinerals['Species']==k].index[0])])
                                        
                n_C_tot = np.sum(Molalites) + \
                    10**(Run_i['CO2(AQ)'].iloc[j])  
                
                MolarFractions = []
                for k in Molalites:
                    MolarFractions.append(k/n_C_tot)
                
                MolarFractionsDF= np.transpose(pd.DataFrame(MolarFractions,MolalitesDF.columns))
                FractionationFactorsDF= np.transpose(pd.DataFrame(FractionationFactors,MolalitesDF.columns))
                MolarFractionsDF.at[0,'CO2(AQ)']= 10**(Run_i['CO2(AQ)'].iloc[j])  / n_C_tot
                FractionationFactorsDF.at[0,'CO2(AQ)']= 0
                
                #Compute for Free moving C in minerals, a eq
                # Compute d13C CO2
                Multipliers = np.asarray(MolarFractionsDF.loc[0]) * \
                    np.asarray(FractionationFactorsDF.loc[0])
                d13C_CO2 = d13C_Mobile - np.sum(Multipliers)
                IsotopicAtEq=[]
                BilanAtEq=  pd.DataFrame(
                    columns=['Species','mol','d13C'])
                    
                for k in FractionationFactorsDF:                    
                    if k != 'CO2(AQ)' :
                        d13C = d13C_CO2 + FractionationFactorsDF[k][0] #Compute d13C of indiviudals species, buidling d13C network
                        IsotopicAtEq.append(float(d13C))
                        BilanAtEq.loc[len(BilanAtEq)]=[k,MolalitesDF[k][0],float(d13C)]
                    
                BilanAtEq.loc[len(BilanAtEq)]=['CO2(AQ)',10**(Run_i['CO2(AQ)'].iloc[j]) ,float(d13C_CO2)]
                IsotopicAtEq.append(float(d13C_CO2))
                
                for k in BilanAtEq['Species']:
                    if k in BilanRemaining['Species'].values:
                        Mol1=max(BilanAtEq['mol'].iloc[BilanAtEq.index.get_loc(BilanAtEq[BilanAtEq['Species']==k].index[0])],0)
                        d13C1=BilanAtEq['d13C'].iloc[BilanAtEq.index.get_loc(BilanAtEq[BilanAtEq['Species']==k].index[0])]
                        Mol2=max(BilanRemaining['mol'].iloc[BilanRemaining.index.get_loc(BilanRemaining[BilanRemaining['Species']==k].index[0])],0)
                        d13C2=BilanRemaining['d13C'].iloc[BilanRemaining.index.get_loc(BilanRemaining[BilanRemaining['Species']==k].index[0])]
                        d13C=d13C1*Mol1/(Mol1+Mol2)+d13C2*Mol2/(Mol1+Mol2)
                        Bilan.at[j,k+" Prod. + Reac."]=d13C
                    d13C=BilanAtEq['d13C'].iloc[BilanAtEq.index.get_loc(BilanAtEq[BilanAtEq['Species']==k].index[0])]
                    if k in FactorsMinerals['Species'].values:
                        Bilan.at[j,k+" Prod."]=d13C
                    else:
                        Bilan.at[j,k]=d13C
                Bilan.at[j,'log zi']=logzi                
                Bilan.at[j,'Run #']=i  
                Bilan.at[j,'Unnaccounted Species (mol)']=n_C_tot_ini-(n_C_tot+np.sum(BilanRemaining['mol']))     
                Bilan.at[j,'d13C Fluid']= round(float(np.sum(np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep)]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep)]['mol'])+10**(Run_i['CO2(AQ)'].iloc[j])) * np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep)]['d13C'])) + 10**(Run_i['CO2(AQ)'].iloc[j]) * d13C_CO2 /(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep)]['mol'])+10**(Run_i['CO2(AQ)'].iloc[j]))),6)
                Bilan.at[j,'d13C Reactive']= d13C_Mobile             
                Bilan.at[j,'d13C System']=round(np.sum(np.asarray(BilanAtEq['mol']) *  np.asarray(BilanAtEq['d13C'])) / (n_C_tot+np.sum(BilanRemaining['mol']))+np.sum(np.asarray(BilanRemaining['mol']) *  np.asarray(BilanRemaining['d13C']) / (n_C_tot+np.sum(BilanRemaining['mol']))),6)
                Bilan.at[j,'d13C TC']=round(float(np.sum(np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)]['mol'])+np.sum(BilanRemaining['mol'])) * np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)]['d13C'])) + np.sum(np.asarray(BilanRemaining['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)]['mol'])+np.sum(BilanRemaining['mol'])) * np.asarray(BilanRemaining['d13C']))),6)
                if BilanAtEq[BilanAtEq['Species'].isin(col_keep2)[~BilanAtEq['Species'].isin(TOC_List)]].empty and BilanRemaining[~BilanRemaining['Species'].isin(TOC_List)].empty:
                    Bilan.at[j,'d13C TIC'] = float('NaN')
                else:
                    Bilan.at[j,'d13C TIC']=round(float(np.sum(np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)[~BilanAtEq['Species'].isin(TOC_List)]]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)[~BilanAtEq['Species'].isin(TOC_List)]]['mol'])+np.sum(BilanRemaining[~BilanRemaining['Species'].isin(TOC_List)]['mol'])) * np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)[~BilanAtEq['Species'].isin(TOC_List)]]['d13C'])) + np.sum(np.asarray(BilanRemaining[~BilanRemaining['Species'].isin(TOC_List)]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2)[~BilanAtEq['Species'].isin(TOC_List)]]['mol'])+np.sum(BilanRemaining[~BilanRemaining['Species'].isin(TOC_List)]['mol'])) * np.asarray(BilanRemaining[~BilanRemaining['Species'].isin(TOC_List)]['d13C']))),6)
                if BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)].empty and BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)].empty:
                    Bilan.at[j,'d13C TOC'] = float('NaN')
                else:
                    Bilan.at[j,'d13C TOC']=round(float(np.sum(np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)]['mol'])+np.sum(BilanRemaining[BilanRemaining['Species'].isin(TOC_List)]['mol'])) * np.asarray(BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)]['d13C'])) + np.sum(np.asarray(BilanRemaining[BilanRemaining['Species'].isin(TOC_List)]['mol'])/(np.sum(BilanAtEq[BilanAtEq['Species'].isin(col_keep2).isin(TOC_List)]['mol'])+np.sum(BilanRemaining['mol'])) * np.asarray(BilanRemaining[BilanRemaining['Species'].isin(TOC_List)]['d13C']))),6)
            
            column_to_move = Bilan.pop("log zi")
            Bilan.insert(0,"log zi", column_to_move)
            column_to_move = Bilan.pop("Run #")
            Bilan.insert(0,"Run #", column_to_move)
            IsotopicData.append(Bilan)

        IsotopicDataAll = pd.concat(IsotopicData)
        IsotopicDataAll.to_csv(path_EQ6 + '/Isotopic_Data.csv', index=False)


if __name__ == '__main__':
    # pathfolder = '/Users/guillaumesiron/Documents/Research/Postdoc_UniBo/Computations_EQ36/Computations_data'
    pathfolder = 'E:\Documents\Work\DEW-Thermotopes\Data_Antoine\Data2'
    path_folder_EQ6_outputs = pathfolder + '/56_10kbar_500C_H2CO3_logzimax19/DMM/FR1'
    path_folder_EQ6_outputs = pathfolder
    computeisotopic(
        path_folder_EQ6_outputs, [0,("CALCITE(SS)",-2),("ARAGONITE",-2)], 673)
