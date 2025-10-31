import streamlit as st
import json
import os
from datetime import datetime
from core.calculations import calcular_sistema
from core.utils import get_hse_from_nasa
import plotly.graph_objects as go
from fpdf import FPDF
import plotly.io as pio


USUARIOS_FILE = "Usuarios.json"

if not os.path.exists(USUARIOS_FILE):
    with open(USUARIOS_FILE, "w") as f:
        json.dump({}, f)

with open(USUARIOS_FILE, "r") as f:
    usuarios = json.load(f)


def salvar_usuario(email, senha, nome):
    usuarios[email] = {"senha": senha, "nome": nome}
    with open(USUARIOS_FILE, "w") as f:
        json.dump(usuarios, f, indent=4)

def atualizar_usuario(email, senha=None, nome=None):
    if senha:
        usuarios[email]["senha"] = senha
    if nome:
        usuarios[email]["nome"] = nome
    with open(USUARIOS_FILE, "w") as f:
        json.dump(usuarios, f, indent=4)


if "logado" not in st.session_state:
    st.session_state.logado = False
if "email" not in st.session_state:
    st.session_state.email = ""
if "tela" not in st.session_state:
    st.session_state.tela = "login"

def tela_cadastro():
    st.title("Cadastro de Usuário")
    nome = st.text_input("Nome completo")
    email = st.text_input("Email")
    senha = st.text_input("Senha", type="password")
    confirmar = st.text_input("Confirmar senha", type="password")

    if st.button("Cadastrar"):
        if not nome or not email or not senha:
            st.warning("Preencha todos os campos.")
        elif senha != confirmar:
            st.error("As senhas não coincidem.")
        elif email in usuarios:
            st.error("Este email já está cadastrado.")
        else:
            salvar_usuario(email, senha, nome)
            st.success("Cadastro realizado com sucesso!")
            st.session_state.tela = "login"

    if st.button("Voltar ao login"):
        st.session_state.tela = "login"


def tela_login():
    st.title("Login")
    email_input = st.text_input("Email")
    senha_input = st.text_input("Senha", type="password")

    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("Entrar"):
            if email_input in usuarios and usuarios[email_input]["senha"] == senha_input:
                st.session_state.logado = True
                st.session_state.email = email_input
                st.success(f"Login bem-sucedido! Bem-vindo {usuarios[email_input]['nome']}!")
                st.session_state.tela = "simulador"
            else:
                st.error("Email ou senha incorretos!")
    with col2:
        if st.button("Cadastrar novo usuário"):
            st.session_state.tela = "cadastro"


def tela_perfil():
    st.title("Editar Perfil")
    email = st.session_state.email
    nome_atual = usuarios[email]["nome"]
    nome = st.text_input("Nome", value=nome_atual)
    senha = st.text_input("Nova senha", type="password")
    confirmar = st.text_input("Confirmar nova senha", type="password")

    if st.button("Salvar alterações"):
        if senha and senha != confirmar:
            st.error("As senhas não coincidem.")
        else:
            atualizar_usuario(email, senha=senha if senha else None, nome=nome)
            st.success("Perfil atualizado com sucesso!")

    if st.button("Voltar"):
        st.session_state.tela = "simulador"


def gerar_pdf(resultados, fig_geracao, fig_invest, nome_cliente):
    os.makedirs("app/plots", exist_ok=True)

    
    for arquivo in os.listdir("app/plots"):
        caminho = os.path.join("app/plots", arquivo)
        if os.path.isfile(caminho):
            os.remove(caminho)

    
    caminho_geracao = "app/plots/geracao.png"
    caminho_invest = "app/plots/invest.png"
    pio.write_image(fig_geracao, caminho_geracao, scale=2)
    pio.write_image(fig_invest, caminho_invest, scale=2)

    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(0, 10, "Relatório do Sistema Fotovoltaico", ln=True, align="C")

    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, f"Cliente: {nome_cliente}", ln=True)
    pdf.cell(0, 10, f"Data: {datetime.now().strftime('%d/%m/%Y')}", ln=True)
    pdf.ln(5)

    for key, value in resultados.items():
        pdf.ln(5)
        pdf.cell(0, 10, f"{key}: {value}", ln=True)

    pdf.ln(10)
    pdf.image(caminho_geracao, w=180)
    pdf.ln(10)
    pdf.image(caminho_invest, w=180)

    pdf.set_y(-20)
    pdf.set_font("Arial", 'I', 10)
    pdf.cell(0, 10, "Projeto criado por Vinicius Consorte Vieira", 0, 0, 'C')

    arquivo_pdf = "relatorio_solar.pdf"
    pdf.output(arquivo_pdf)
    return arquivo_pdf


def tela_simulador():
    st.success(f"Bem-vindo! Usuário logado: {usuarios[st.session_state.email]['nome']}")

    st.markdown("<h1 style='text-align: center; color: #1F4E79;'>Simulador de Sistema Fotovoltaico</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color:#333;'>Calcule número de painéis, investimento e payback do seu sistema solar</p>", unsafe_allow_html=True)
    st.markdown("---")

    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Editar Perfil"):
            st.session_state.tela = "perfil"
            return
    with col2:
        if st.button("Logout"):
            st.session_state.tela = "login"
            st.session_state.logado = False
            st.session_state.email = ""
            return

    
    st.subheader("Dados do local e consumo")
    lat = st.number_input("Latitude do local", value=-23.550000, format="%.6f", step=0.000001)
    lon = st.number_input("Longitude do local", value=-46.630000, format="%.6f", step=0.000001)
    demanda = st.number_input("Consumo médio mensal (kWh)", value=300.0, step=1.0)

    
    st.subheader("Dados do sistema fotovoltaico")
    potencia_painel = st.number_input("Potência de cada painel (W)", value=400.0, step=1.0)
    preco_painel = st.number_input("Preço de cada painel (R$)", value=1000.0, step=1.0)
    cobertura = st.number_input("Cobertura da demanda (0 a 1)", value=1.0, min_value=0.0, max_value=1.0, step=0.01)
    tarifa = st.number_input("Custo médio da energia (R$/kWh)", value=0.9, step=0.01)
    perdas = st.number_input("Perdas do sistema (fração, ex: 0.2 para 20%)", value=0.2, min_value=0.0, max_value=1.0, step=0.01)
    st.markdown("---")

    if st.button("Gerar Relatório"):
        
        num_paineis, media_geracao, investimento, payback = calcular_sistema(
            lat, lon, demanda, potencia_painel, preco_painel,
            cobertura, tarifa, perdas
        )

        st.subheader("Resultados do Relatório")
        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="Número de painéis", value=num_paineis)
            st.metric(label="Geração média mensal (kWh)", value=f"{media_geracao:.1f}")
        with col2:
            st.metric(label="Investimento total (R$)", value=f"{investimento:.2f}")
            st.metric(label="Payback (anos)", value=f"{payback:.1f}")

       
        try:
            hse_days, days_in_month = get_hse_from_nasa(lat, lon)
        except Exception as e:
            st.warning(f"Falha ao consultar NASA POWER. Usando valores padrão: {e}")
            hse_days = [5]*12
            days_in_month = [30,31]*6

        potencia_painel_kw = potencia_painel / 1000
        pr = 1 - perdas
        geracao_mensal = [round(hse_days[i]*days_in_month[i]*potencia_painel_kw*pr,2) for i in range(12)]
        meses = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]

        
        fig1 = go.Figure(data=go.Bar(x=meses, y=geracao_mensal, marker_color='#FFA500'))
        fig1.update_layout(
            yaxis_title="kWh",
            xaxis_title="Mês",
            template="plotly_white",
            title="Geração Mensal Estimada",
            title_x=0.5
        )
        st.plotly_chart(fig1, use_container_width=True)

        
        economia_mensal = [media_geracao * tarifa] * 12
        economia_acumulada = [sum(economia_mensal[:i+1]) for i in range(12)]
        investimento_total = investimento

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=meses,
            y=[investimento_total]*12,
            name="Investimento Total",
            marker_color="#D61207",
            opacity=0.6
        ))
        fig2.add_trace(go.Scatter(
            x=meses,
            y=economia_acumulada,
            name="Economia Acumulada",
            mode='lines+markers',
            line=dict(color='#2ECC40', width=4),
            marker=dict(size=8)
        ))
        fig2.update_layout(
            yaxis_title="R$",
            xaxis_title="Mês",
            template="plotly_white",
            legend=dict(x=0.7, y=0.95),
            title="Investimento vs Economia Acumulada",
            title_x=0.5
        )
        st.plotly_chart(fig2, use_container_width=True)

     
        resultados = {
            "Número de painéis": num_paineis,
            "Geração média mensal (kWh)": f"{media_geracao:.1f}",
            "Investimento total (R$)": f"{investimento:.2f}",
            "Payback (anos)": f"{payback:.1f}"
        }
        nome_cliente = usuarios[st.session_state.email]["nome"]
        arquivo_pdf = gerar_pdf(resultados, fig1, fig2, nome_cliente)
        st.success("PDF gerado com sucesso!")
        with open(arquivo_pdf, "rb") as f:
            st.download_button(
                label="⬇️ Baixar Relatório PDF",
                data=f,
                file_name=arquivo_pdf,
                mime="application/pdf"
            )

    st.markdown("---")
    st.markdown("<p style='text-align: center; font-size:12px; color:gray;'>Projeto criado por Vinicius Consorte Vieira</p>", unsafe_allow_html=True)


if st.session_state.tela == "login":
    tela_login()
elif st.session_state.tela == "cadastro":
    tela_cadastro()
elif st.session_state.tela == "perfil":
    tela_perfil()
elif st.session_state.tela == "simulador":
    tela_simulador()
