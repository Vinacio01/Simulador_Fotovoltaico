# Simulador de Sistema Solar Fotovoltaico 

Este projeto é um **simulador de sistemas fotovoltaicos** desenvolvido em Python com **Streamlit** para interface web, **Plotly** para gráficos interativos e **FPDF** para geração de relatórios em PDF.  

O objetivo é calcular:

- Número de painéis necessários para atender determinada demanda de energia.  
- Geração mensal estimada em kWh.  
- Investimento total e payback do sistema.  

---

## Tecnologias e Bibliotecas

- Python 3.11+  
- [Streamlit](https://streamlit.io/) – Interface web interativa  
- [Plotly](https://plotly.com/python/) – Gráficos interativos  
- [FPDF](https://pyfpdf.github.io/fpdf2/) – Geração de PDFs  
- [Requests](https://docs.python-requests.org/) – Consulta à API NASA POWER  

---

## Estrutura do Projeto
```
Simulador-Sistema-Fotovoltaico/
├── app/                   
│   ├── plots/             
│   └── ui_streamlit.py    
│
├── core/                  
│   ├── calculations.py    
│   └── utils.py           
│
├── data - clima/          
│   └── irradiance_sample.csv
│
├── imagens/               
│   ├── 1.jpg
│   └── 2.jpg
│
├── tests/                 
├── main.py                
├── requirements.txt       
└── README.md              
```


---

## Como Rodar

### 1. Clonar o repositório

```bash
git clone https://github.com/Vinicius01/Simulador-Solar-Fotovoltaico.git
cd Simulador-Solar-Fotovoltaico

pip install -r requirements.txt
streamlit run app/ui_streamlit.py
```

## Imagens do Projeto

![Imagem 1](https://i.imgur.com/2ud9cjh.jpeg)
![Imagem 2](https://i.imgur.com/oq8jnpT.jpeg)
