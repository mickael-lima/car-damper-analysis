# Uma série de funções para uma análise teórica rápida com os dados que virão do Arduino UNO.
#
# Esse script possui alguns pontos fracos, como o fato do mesmo ter que ser usado corretamente
# Para que tudo funcione de forma harmônica (não consegui implementar um try/except legal).:w
#
# NOTE: testar em PCs mais fracos

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

import keyboard
import serial
import time
import csv

# Constantes usadas para a medição
m_carro = 1200 # Massa do carro, em kg.
amplitude_inicial = 25 # Distância inicial do sensor até o amortecedor, em cm
temperatura_ar = 30 # Em graus celcius

# Substituir pela porta atual do Arduino, pode mudar dependendo do S.O
# Essa porta pode ser encontrada no Windows indo em "Gerenciamento de Dispositivo"
# e no Linux com o comando "dmesg -w" ou listando todos os "/dev/tty*".
serial_arduino = "COM2" 

def get_velocidade_do_som(temp_ar):
    """
    Retorna a velocidade do som, em cm/microsegundo, em função da temperatura. 
    https://www.weather.gov/media/epz/wxcalc/speedOfSound.pdf
    """
    return 0.5144444 * 643.855 * ((temp_ar + 273.15) / 273.15)**(0.5) * 0.0001

def distancia(tempo, temp_ar):
    """
    Calcula a distância em função do tempo de ida e volta calculados pelo Arduino. Seguindo o
    datasheet do SR-HC04, considera-se um M.U. A distância é retornada em cm.
    """
    return get_velocidade_do_som(temp_ar) * (tempo / 2)

def criar_csv(ard_com_port, nome_csv):
    """
    Lê os dados vindo do sonar no Arduino, faz os cálculos necessários e cria uma planilha 2xN
    onde N é o número de leituras executadas pelo Arduino. Por convenção, a primeira coluna da 
    planilha será o tempo e a segunda coluna será a distância calculada em distancia().
    """
    ser = serial.Serial(ard_com_port, 115200, timeout = 1)
    time.sleep(2) # Necessário por causa do bootloader do Arduino

    ser.write("START".encode('utf-8'))

    # Essa concatenação de strings servirá para gerar planilhas com nomes diferentes a cada vez 
    # que essa função for chamada.
    with open(nome_csv, 'w', newline='', encoding='utf8') as file:
        print("[log] Medindo...")
        print("[log] Pressione [C] para interromper a leitura do sensor")

        writer = csv.writer(file)
        campo = ['Tempo (s)', 'Distância (cm)']

        writer.writerow(campo)
        
        while not keyboard.is_pressed("c"):

            # NOTE: melhorar essa sintaxe, tanto por performace quanto pra legibilidade
            output_arduino = ser.readline().decode()

            # Leia os comentários no arquivo main.cpp do Arduino
            tempo_desloc_som = int(output_arduino.split()[0]) # Parsing de string e conversão para inteiro
            tempo_sensor = int(output_arduino.split()[1]) / (10**3) # Conversão de microsegundos para segundos

            dist = distancia(tempo_desloc_som, temperatura_ar)
            writer.writerow([tempo_sensor, dist])

        print("[log] Interrompendo escrita")
        ser.close()

    
def f_amortecimento(t, b, omega, phi):
    """
    Função Posição x Tempo para o caso de subamortecimento (utilizado na maioria dos carros).
    Essa forma pode ser encontrada resolvendo a EDO que descreve o fenômeno. Essa descrição
    pode ser aprimorada se usar o modelo "quarter car".

    A - Amplitude inicial.
    b - coef. de amortecimento.
    omega - frequência angular.
    phi - const. de fase.

    Essa função não é utilizada diretamente, agirá apenas como um "ponteiro de função" para se
    encaixar os pontos do plot e assim gerar uma curva suficientemente aproximada utilizando-se
    de métodos numéricos apropridos.
    """
    return amplitude_inicial * np.exp( (-b/(2*m_carro)) * t  ) * np.cos(omega * t + phi)

def plot_pontos(nome_csv):
    """
    Expressa os pontos da planilha CSV em forma de gráfico Posição (cm) x Tempo (s)
    """
    dataframe = pd.read_csv(nome_csv)

    plt.plot(dataframe['Tempo (s)'], dataframe['Distância (cm)'], 'ro')
    plt.xlabel('t (s)')
    plt.ylabel('x (cm)')

    plt.show()

def interpolar_e_plotar(nome_csv):
    """
    Computa os valores das constantes definidas em f_amortecimento() a partir dos dados medidos e
    anotados em uma planilha. Utiliza-se dos métodos de mínimos quadrado.
    """
    dataframe = pd.read_csv(nome_csv)

    # Duas matrizes Nx1 com os valores da planilha
    m_tempo = dataframe['Tempo (s)'].to_numpy()
    m_dist = dataframe['Distância (cm)'].to_numpy()

    # p0 são chutes iniciais para aplicar o método  
    popt, pcov = curve_fit(f_amortecimento, m_tempo, m_dist, p0=[0.2, 500, 1], maxfev=10000)

    # Plota a curva e os pontos, respectivamente
    plt.plot(m_tempo, f_amortecimento(m_tempo, *popt), 'g--', label='const: b=%5.3f, omega=%5.3f, phi=%5.3f' %tuple(popt))
    plt.plot(dataframe['Tempo (s)'], dataframe['Distância (cm)'], 'bo')

    plt.xlabel("Tempo (s)")
    plt.ylabel("Altura (cm)")

    plt.legend()
    plt.show()

if __name__ == '__main__':

    input("Pressione [ENTER] para começar a medição...")

    # NOTE: Procurar uma alternativa melhor para essa nomenclatura de CSV
    nome_csv = 'medicao-' + str(time.time_ms()) + '.csv'

    criar_csv(serial_arduino, nome_csv)
    interpolar_e_plotar(nome_csv)