"""
Created on Thu Mar  7 10:54:32 2024

@author: Sami
"""

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import matplotlib.dates as mdates
import numpy as np
import math

#path

MEASUREMENTS_PATH = "C:/Users/Sami/OneDrive/Bureau/20230905_modulemeasurements.csv"
SENSORS_PATH = "C:/Users/Sami/OneDrive/Bureau/20230905_modulesensorvalues.csv"
DOC_PATH = "C:/Users/Sami/OneDrive/Bureau/Module_Doc.txt"
NUM_PATH = "C:/Users/Sami/OneDrive/Bureau/Module_Num.txt"

@st.cache_data
def Load_Measurments():
    try :
        return pd.read_csv(MEASUREMENTS_PATH)
    except Exception as e:
        st.error(f"Erreur lors du chargement de measurements : {e}")
        return pd.DataFrame()

@st.cache_data
def Load_Sensors():
    try:
        return pd.read_csv(SENSORS_PATH)
    except Exception as e:
        st.error(f"Erreur lors du chargement de sensors : {e}")
        return pd.DataFrame()

@st.cache_data
def Load_Doc():
   try:
       return pd.read_csv(DOC_PATH, sep =';')
   except Exception as e:
       st.error(f"Erreur lors du chargement de doc : {e}")
       return pd.DataFrame()
    

@st.cache_data
def Load_Num():
    try:
        return pd.read_csv(NUM_PATH, sep =';')
    except Exception as e:
        st.error(f"Erreur lors du chargement de num : {e}")
        return pd.DataFrame()
    
#multiplot des puissances de chaque module

def Multiplot_Power(df):
    try:
        df['ModTime'] = pd.to_datetime(df['ModTime'])
        latest_date = df['ModTime'].max().strftime('%Y-%m-%d')
    
        modules = sorted(df['ModuleID'].unique())
        n_modules = len(modules)
    
        ncols = 5
        nrows = math.ceil(n_modules / ncols)
    
        figsize = (ncols * 5, nrows * 4)  # Taille augmentée pour laisser de l’espace
        fig, axs = plt.subplots(nrows=nrows, ncols=ncols, figsize=figsize, sharex=True)
        axs = axs.flatten()
    
        for idx, module_id in enumerate(modules):
            ax = axs[idx]
            module_data = df[df['ModuleID'] == module_id]
    
            ax.plot(
                module_data['ModTime'],
                module_data['Pmpp'],
                label=f'Module {module_id}',
                color='royalblue',
                linewidth=2
            )
    
            ax.set_ylabel('Puissance (W)', fontsize=22)
            ax.tick_params(axis='x', labelrotation=45, labelsize=20)
            ax.tick_params(axis='y', labelsize=20)
    
            ax.xaxis.set_major_locator(mdates.HourLocator(interval=6))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    
            ax.legend(loc='upper left', fontsize=20)
    
        for i in range(n_modules, len(axs)):
            fig.delaxes(axs[i])
    
        fig.suptitle(
            f'Puissance des modules au cours du temps – {latest_date}',
            fontsize=24,
            fontweight='bold'
        )
    
        fig.tight_layout(rect=[0, 0.03, 1, 0.95], pad=2.5)
        st.pyplot(fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Erreur lors du tracage du Multiplot :{e}")


def Integration_Power(df):
    
    try: 
        # Convertir ModTime
        df['ModTime'] = pd.to_datetime(df['ModTime'])
        
        # Grouper les données par ModuleID
        groupes_modules = df.groupby('ModuleID')
        
        productions_par_module = []
    
        for module_id, groupe_module in groupes_modules:
            puissance_produite = groupe_module['Pmpp']
            
            if len(groupe_module) > 1:
                delta_t = (groupe_module['ModTime'].iloc[1] - groupe_module['ModTime'].iloc[0]).total_seconds()
            else:
                delta_t = 60  # Valeur par défaut de secours
            
            energie_produite = np.trapz(puissance_produite, dx=delta_t)
            energie_kWh = energie_produite / (1000 * 3600)
            
            productions_par_module.append((module_id, energie_kWh))
        
        # Créer DataFrame de production
        df_prod = pd.DataFrame(productions_par_module, columns=["ModuleID", "Production (kWh)"])
        
        df_prod = df_prod[~df_prod["ModuleID"].isin([1, 15])]
        # Affichage HTML
        st.markdown("### Production d'énergie par module")
        st.write(df_prod.style.format({"Production (kWh)": "{:.3f}"}), unsafe_allow_html=True)
        
        # Bar plot
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.bar(df_prod["ModuleID"].astype(str), df_prod["Production (kWh)"], color='skyblue')
        
        #Calcul de la moyenne
        moyenne = df_prod["Production (kWh)"].mean()
       
        # Ligne horizontale pour la moyenne
        ax.axhline(y=moyenne, color='red', linestyle='--', linewidth=2, label=f'Moyenne = {moyenne:.2f} kWh')
        
        ax.set_title("Production totale par module", fontsize=16, fontweight='bold')
        ax.set_xlabel("Module ID")
        ax.set_ylabel("Énergie (kWh)")
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', linestyle='--', alpha=0.6)
        
        ax.legend()
    
        # Affichage dans Streamlit
        st.pyplot(fig)
    
    except Exception as e:
        st.error(f"Erreur lors du calcule du productible :{e}")

# #méthode Lionel
# groupes_modules = df.groupby('ModuleID')
# prod  = []

# for module_id, groupe_module in groupes_modules:
#     production = groupe_module['Pmpp'].sum()/60/1000
#     prod.append((module_id, production))
    
    
def build_df_merge(df, df2):
    try:
        df_irrad = df2[df2["sensorID"].isin([3])].iloc[:, :3]
        df_irrad.rename(columns={"sensTime": "ModTime"}, inplace=True)
        df_irrad['ModTime'] = pd.to_datetime(df_irrad['ModTime'])
        df["ModTime"] = pd.to_datetime(df["ModTime"])
        return pd.merge(df, df_irrad, on='ModTime')
    
    except Exception as e:
        st.error(f"Erreur lors du merge :{e}")

def IscVSIrradiance(df,df2):
    
    try:

        #multiplot de Isc(Irradiance) etc...
       
        
        df_irrad = df2[df2["sensorID"].isin([3])].iloc[:,:3]  # Sélectionner les lignes où "sensorID" est égal à 3 et les trois premières colonnes
        
        # Renommer la colonne "sensTime" en "ModTime"
        df_irrad.rename(columns={"sensTime": "ModTime"}, inplace=True)
        
        df_irrad.reset_index(drop =True)
        
        
        df_irrad['ModTime'] = pd.to_datetime(df_irrad['ModTime'])
        
        df_merge = build_df_merge(df, df2)
        
        
        
        # # st.pyplot(fig4)
        # Titre de l'application
        st.title("Visualisation des paramètres photovoltaïques en fonction de l'éclairement")
        
        # Sélection de l'id du module
        id_module = st.sidebar.selectbox('Sélectionner l\'ID du module',sorted(df_merge[~df_merge['ModuleID'].isin([1, 15])]['ModuleID'].unique()))
        
        # Filtrez le DataFrame pour obtenir les données du module sélectionné
        df_selected = df_merge[df_merge['ModuleID'] == id_module]
        
        # Création des sous-graphiques
        fig, axs = plt.subplots(2, 2, figsize=(12, 8),tight_layout=True)
        axs = axs.ravel()
        
        # Liste des colonnes à tracer
        cols_to_plot = ['Isc', 'FF', 'Voc', 'Pmpp']
        
        # Tracer chaque colonne par rapport à l'éclairement
        for i, col in enumerate(cols_to_plot):
            axs[i].scatter(df_selected['sensValue'], df_selected[col], marker='+', color='blue')
            axs[i].set_xlabel('Eclairement')
            axs[i].set_ylabel(col)
            axs[i].set_title(f'{col} vs Eclairement (Module {id_module})')
        
        # Affichage des sous-graphiques
        st.pyplot(fig)
        
    except Exception as e:
        st.error(f"Erreur lors du tracé :{e}")





def ProcessData(df2, df, df_num,df_doc):
    
    try:
        df_merge = build_df_merge(df, df2)
        
        # 1. Extraire les températures "problème" (capteurs > 100 sauf 101)
        df_Temp = df2[df2["sensorID"] > 100].iloc[:, 0:3]
    
        # 2. Extraire les valeurs de référence du capteur 101
        df_ref = df_Temp[df_Temp["sensorID"] == 101][["sensTime", "sensValue"]].rename(columns={"sensValue": "ref_Temp"})
    
        # 3. Fusionner pour récupérer la température de référence à la même datetime
        df_Temp = df_Temp.merge(df_ref, on="sensTime", how="left")
    
        # 4. Remplacer les valeurs aberrantes
        df_Temp.loc[(df_Temp["sensValue"] > 100) , "sensValue"] = df_Temp.loc[df_Temp["sensValue"] > 100 , "ref_Temp"]
    
        # 5. Supprimer la colonne temporaire de référence
        df_Temp = df_Temp.drop(columns=["ref_Temp"])
        
        df_Temp.rename(columns = {"sensorID" : "TempID"}, inplace = True)
        
        df_num = pd.read_csv("C:/Users/Sami/OneDrive/Bureau/Module_Num.txt", sep = ';')
        
        df_doc = pd.read_csv("C:/Users/Sami/OneDrive/Bureau/Module_Doc.txt", sep = ';')
        
        df_specs = pd.merge(df_num, df_doc, on = "Name_Serie")
        
        df_specs = df_specs[["Name_Serie","Num_Ines","ModuleID","TempID", "Temp_Pmax","Temp_Voc","Temp_Isc"]]
        
        df_specs["id"] = df_specs["Name_Serie"]+' '+df_specs["Num_Ines"].astype(str).str[-3:]
        
        df_Temp2 = pd.merge(df_Temp, df_specs, on = "TempID")
        
        df_Temp2.rename(columns = {"sensValue" : "TempModule","sensTime" : "ModTime" }, inplace = True) 
        
        df_Voc = df_merge[["ModTime","ModuleID","Voc"]]
        
        df_Temp3 = df_Temp2[["ModTime","TempModule","ModuleID","Temp_Voc"]]
        
        # Convertir la colonne 'ModTime' en datetime64[ns] dans df_Voc
        df_Voc['ModTime'] = pd.to_datetime(df_Voc['ModTime'])
        
        # Convertir la colonne 'ModTime' en datetime64[ns] dans df_Temp3
        df_Temp3['ModTime'] = pd.to_datetime(df_Temp3['ModTime'])
        
        # Fusionner les deux DataFrames sur les colonnes 'ModuleID' et 'ModTime'
        df_all = pd.merge(df_Voc, df_Temp3, on=["ModuleID", "ModTime"], how="inner")
        
        
        df_all["Voc_corr2"] = df_all["Voc"]/(1+(df_all["Temp_Voc"]/100)*(df_all["TempModule"]-25))
        
        df_refcell = df_merge[["ModTime","sensValue"]]
        
        df_refcell = df_refcell.rename(columns = {"sensValue" : "Irradiance"})
        
        df_merged = pd.merge(df_all,df_refcell,on="ModTime", how = 'inner')
        
        df_merged = df_merged.drop_duplicates()
    
        df1 = df_merge[["ModTime","ModuleID","Voc","Pmpp","Isc","FF"]]
        
        df2 = df_merged[["ModTime","ModuleID","TempModule","Irradiance","Temp_Voc","Voc_corr2"]]
        
        df3 = pd.merge(df1,df2,on = ["ModTime","ModuleID"])
        
        df4 = pd.merge(df3, df_specs, on =["ModuleID","Temp_Voc"])
        
        df4['Temp_FF'] = df4["Temp_Pmax"]/df4["Temp_Voc"]*df4["Temp_Isc"]
        
        df4["Isc_corr"] = df4["Isc"]/(1+(df4["Temp_Isc"]/100)*(df4["TempModule"]-25))
        
        df4["Pmpp_corr"] = df4["Pmpp"]/(1+(df4["Temp_Pmax"]/100)*(df4["TempModule"]-25))
        
        df4["FF_corr"] =  df4["FF"]/(1+(df4["Temp_FF"]/100)*(df4["TempModule"]-25))
        
        
        df7b = df4
    
    
        dff = df7b[["ModTime","ModuleID","Voc","Voc_corr2","Isc","Isc_corr","Pmpp","Pmpp_corr","FF","FF_corr","TempModule","Irradiance"]]
        
        dff = dff[~(dff == 0).any(axis=1)]
        
        return dff
    
    except Exception as e:
        st.error(f"Erreur lors du process  :{e}")

def write_df(dff):
    st.title("DataFrame des données PV brutes")
    st.write(Load_Measurments())
    st.title("DataFrame des données PV traitées")
    st.write(dff.reset_index())
    
def Parametres_corr(dff):
    
    try:
    
        st.title("Visualisation des paramètres photovoltaiques corrigés et non corrigés en température vs eclairement")
        
        # Sélection de l'id du module
        id_module2 = st.sidebar.selectbox('Sélectionner l\'ID du module',sorted(dff[~dff['ModuleID'].isin([1, 15])]['ModuleID'].unique()))
        
        # Filtrez le DataFrame pour obtenir les données du module sélectionné
        df_selected2 = dff[dff['ModuleID'] == id_module2]
        
        # Création des sous-graphiques
        figg, axxs = plt.subplots(2, 2, figsize=(12, 8),tight_layout=True)
        axxs = axxs.ravel() 
        
        # Liste des colonnes à tracer
        cols_to_plot = [['Isc','Isc_corr'], ['FF','FF_corr'], ['Voc','Voc_corr2'], ['Pmpp','Pmpp_corr']]
        
        ys = ["Isc (A)","FF","Voc (V)","Pmpp (W)"]
        
        # Tracer chaque colonne par rapport à l'éclairement
        for i, (sublist, ylabel) in enumerate(zip(cols_to_plot, ys)):
            colors = ["blue", "red"]
            for j, element in enumerate(sublist):
                axxs[i].scatter(df_selected2['Irradiance'], df_selected2[element], marker='+', color=colors[j],label = f"{element}")
                axxs[i].legend()
            axxs[i].set_xlabel('Irradiance en W/m²')
            axxs[i].set_ylabel(ylabel) 
        
        
        # Affichage des sous-graphiques
        st.pyplot(figg)
        
    except Exception as e:
        st.error(f"Erreur innatendue  :{e}")
        
def menu():
    
    df = Load_Measurments()
    df2 = Load_Sensors()
    df_num = Load_Num()
    df_doc = Load_Doc()
        
   
    # Ajout des options de sidebar
    menu = st.sidebar.radio("📊 Choisir une analyse :", [
        "Visualisation de la puissance des modules",
        "Production d'énergie par module",
        "Paramètres PV vs Eclairement ",
        "Paramètres PV corrigés et non corrigés en Temperature vs Eclairement"
    ])

    if menu == "Visualisation de la puissance des modules":
        Multiplot_Power(df)

    elif menu == "Production d'énergie par module":
        Integration_Power(df)

    elif menu == "Paramètres PV vs Eclairement ":
        IscVSIrradiance(df,df2)

    elif menu == "Paramètres PV corrigés et non corrigés en Temperature vs Eclairement":
        dff = ProcessData(df2,df_num=df_num,df=df,df_doc=df_doc)
        write_df(dff)
        Parametres_corr(dff)
    
    

def main():

    menu()




    


if __name__ == '__main__':
    main()
    


