#include <Arduino.h>
#include <NewPing.h>

/*
  O código abaixo tem como objetivo interfacear os valores lidos no sensor HC-SR04 com um computador. 
  Apesar de ser possível realizar todos os cálculos no Arduino UNO e, por fim, enviá-los até o serial
  de forma já calculados, é interessante fazer os cálculos de distância no PC, visto que o ATMega não
  possui uma FPU e, inevitavelmente, o programa será levemente comprometido pelo delay entre converter 
  pontos flutuantes para binários inteiros
*/

constexpr byte PIN_TRIGGER{9};
constexpr byte PIN_ECHO{10};

constexpr byte MAX_DIST{255}; // Máxima distância de medida, em cm
constexpr uint16_t STEP{250}; // Intervalos, em ms, para se tomar medidas

// Necessário para assegurar uma boa medição de tempo
bool start = false;
uint32_t tempo_inicial{0};

// Inicia um novo objeto NewPing (biblioteca externa)
NewPing sonar(PIN_TRIGGER, PIN_ECHO, MAX_DIST);

void measure() {
  // Necessário para assegurar uma boa medição da distância, de acordo com o próprio datasheet
  delayMicroseconds(50);

  if (Serial.availableForWrite() > 0) {
    // O primeiro print exibe o tempo (em microsec) de ida e volta da onda sonora (cálculo da dist).
    // O segundo retorna o tempo t (em milisegundos) em que o sensor mediu (eixo do tempo).
    Serial.print(sonar.ping()); 
    Serial.print(" ");
    Serial.println(millis() - tempo_inicial);
  }

  delay(STEP);
}

void setup() {
  Serial.begin(115200);
}

void loop() {
  // O start da medição é comando diretamente pelo computador para garantir a maior sincronia possível.
  // Esse método possui um atraso de microssegundo que não deve ser relevante para o projeto.
  if (Serial.available() > 0 && Serial.readString() == "START") {
    start = true;
    tempo_inicial = millis();
  }

  if (start)
    measure();
}