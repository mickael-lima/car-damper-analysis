## `car-damper-analysis`

Um pequeno programa utilizado para medir e computar elementos referentes ao amortecimento subcrítico utilizando o sensor SR-HC04 e um Arduino UNO R3. Os cálculos são feitos utilizando-se de Python, enquanto a medição em tempo real é feita no microprocessador do ATMega. Apesar de sua generalização para qualquer tipo de oscilação amortecida subcrítica, seu uso prático está em estudar o sistema de amortecimento de um carro do ponto de vista teórico físico.

#### Como utilizar

A compilação e upload do binário para o Arduino é feito utilizando o [PlatformIO](https://docs.platformio.org/en/latest/what-is-platformio.html). O arquivo `src/main.cpp` também pode ser compilado e upado a partir da Arduino IDE, necessitando de alguns ajustes simples.

O cálculo e plotagem é executado a partir do arquivo `damper.py`. O passo-a-passo, portanto, consiste em:

1. Compilar e upar `main.cpp` até o Arduino.
2. Edite o arquivo `damper.py` para atribuir os valores da medição (porta serial do Arduino, massa do carro, amplitude inicial, etc).
3. Conectar o sonar no Arduino, seguindo as instruções comentadas em `main.cpp`.
4. Ao ligar o Arduino, o mesmo esperará a execução de `damper.py` para começar a medição.
5. Execute `damper.py`, siga as instruções que aparecerão no CLI.