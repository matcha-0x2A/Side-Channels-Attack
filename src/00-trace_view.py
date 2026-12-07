import matplotlib.pyplot as plt
import scipy.io
import numpy as np

# Fonction pour explorer et visualiser un fichier .mat
def explore_mat_file(file_path, file_name):
    # Charger le fichier .mat
    data = scipy.io.loadmat(file_path)
    
    print(f"\nContenu du fichier {file_name}:")
    print(data.keys())  # Affiche les clés disponibles dans le fichier
    
    # Parcourir chaque variable dans le fichier
    for key in data.keys():
        if not key.startswith('__'):  # Ignorer les métadonnées internes de MATLAB
            print(f"\nVisualisation de '{key}' (shape: {data[key].shape})")
            values = data[key]
            
            # Si c'est une matrice 2D (comme des traces)
            if len(values.shape) == 2:
                plt.figure(figsize=(10, 6))
                if values.shape[0] > values.shape[1]:  # Plus de lignes que de colonnes (traces)
                    # Tracer quelques traces (limité à 5 pour lisibilité)
                    for i in range(min(5, values.shape[0])):
                        plt.plot(values[i, :], label=f'Trace {i+1}')
                    plt.title(f'Traces dans {key} ({file_name})')
                    plt.xlabel('Échantillons')
                    plt.ylabel('Amplitude')
                    plt.legend()
                else:  # Plus de colonnes que de lignes (cas rare)
                    plt.plot(values.T)
                    plt.title(f'Données dans {key} ({file_name})')
                    plt.xlabel('Échantillons')
                    plt.ylabel('Valeur')
                plt.grid(True)
                plt.show()
            
            # Si c'est un tableau 1D (comme PTI ou CTO)
            elif len(values.shape) == 1:
                plt.figure(figsize=(10, 6))
                plt.hist(values, bins=50, color='skyblue', edgecolor='black')
                plt.title(f'Histogramme de {key} ({file_name})')
                plt.xlabel('Valeur')
                plt.ylabel('Fréquence')
                plt.grid(True)
                plt.show()
            
            # Si c'est un tableau avec plus de dimensions
            else:
                print(f"Forme non gérée pour {key}: {values.shape}")

# Liste des fichiers à visualiser
mat_files = {
    './data/Traces.mat': './data/Traces.mat'
    #,
    #'./data/PTI.mat': './data/PTI.mat',
    #'./data/CTO.mat': './data/CTO.mat'
}

# Explorer et visualiser chaque fichier
for name, path in mat_files.items():
    explore_mat_file(path, name)

# Afficher toutes les figures
plt.show()