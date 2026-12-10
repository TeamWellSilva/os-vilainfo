import streamlit as st
from streamlit_drawable_canvas import st_canvas
from fpdf import FPDF
from PIL import Image
from datetime import datetime
import os

st.set_page_config(page_title="VILAINFO - Ordem de Serviço", layout="centered")

# --- CABEÇALHO DO APLICATIVO ---
LOGO_PATH = "logo_vilainfo.png"

# Tenta carregar o logo da VILAINFO
if os.path.exists(LOGO_PATH):
    st.image(LOGO_PATH, width=220)
else:
    st.title("⚡ VILAINFO")
    st.caption("Serviços de Informática & Assistência Técnica")

st.markdown("### 📋 Emissão de Ordem de Serviço (Coleta / Entrega)")
st.write("Preencha os dados no celular e colete a assinatura do cliente na tela.")

# --- FUNÇÃO AUXILIAR PARA EVITAR ERRO DE ACENTUAÇÃO NO FPDF ---
def limpar_texto(texto):
    if not texto:
        return ""
    return texto.encode("latin-1", "replace").decode("latin-1")

# --- FORMULÁRIO ---
with st.container():
    col1, col2 = st.columns([2, 1])
    with col1:
        tipo_mov = st.selectbox(
            "Tipo de Movimentação",
            ["Retirada para Laboratório", "Entrega / Devolução", "Atendimento no Local"]
        )
    with col2:
        num_os = st.text_input("Número da OS", value=datetime.now().strftime("%Y%m%d-%H%M"))
    
    st.subheader("1. Dados do Cliente")
    cliente = st.text_input("Nome do Cliente / Empresa")
    documento = st.text_input("CPF / CNPJ")
    telefone = st.text_input("Telefone / WhatsApp")
    endereco = st.text_input("Endereço de Coleta/Entrega")

    st.subheader("2. Equipamento e Checklist")
    equipamento = st.text_input("Equipamento (Ex: Notebook Dell Inspiron 15)")
    serial = st.text_input("Nº de Série / Patrimônio")
    acessorios = st.multiselect(
        "Acessórios inclusos",
        ["Fonte/Carregador", "Cabo de Força", "Mouse", "Teclado", "Maleta/Capa", "Nenhum"]
    )
    estado_fisico = st.multiselect(
        "Estado Físico na Coleta",
        ["Íntegro / Sem avarias", "Riscos na carcaça", "Tela trincada/manchada", "Dobradiça folgada", "Faltando parafusos/pés"]
    )
    obs_fisicas = st.text_area("Observações / Defeito Relatado / Serviço Executado")
    valor = st.text_input("Valor Estimado / Total (R$)", value="0,00")

# --- CAMPO DE ASSINATURA ---
st.subheader("3. Assinatura do Cliente")
st.write("Peça para o cliente assinar com o dedo no quadro abaixo:")

canvas_result = st_canvas(
    fill_color="rgba(255, 255, 255, 0)",
    stroke_width=3,
    stroke_color="#000000",
    background_color="#F0F2F6",
    height=180,
    width=340,
    drawing_mode="freedraw",
    return_image_data=True,
    key="assinatura_cliente",
)

# --- FUNÇÃO PARA GERAR PDF COM O LOGO ---
def gerar_pdf(assinatura_path):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Inserção do Logo no PDF (se existir)
    if os.path.exists(LOGO_PATH):
        pdf.image(LOGO_PATH, x=15, y=10, w=45)
        pdf.set_xy(65, 12)
    else:
        pdf.set_xy(15, 12)
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 7, "VILAINFO", ln=True)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 5, "SERVICOS DE INFORMATICA & ASSISTENCIA TECNICA", ln=True)
        pdf.set_xy(65, 12)

    # Dados da Empresa no Cabeçalho
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 5, "VILAINFO - Solucoes em TI", ln=True, align="R")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4, "CNPJ: 00.000.000/0001-00", ln=True, align="R")
    pdf.cell(0, 4, "Contato: (19) 99999-0000 | vilainfo.ti@gmail.com", ln=True, align="R")
    pdf.ln(12)

    # Título da OS
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, limpar_texto(f"ORDEM DE SERVICO N. {num_os}"), border="B", ln=True, align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(
        0, 6,
        limpar_texto(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M')} | Tipo: {tipo_mov}"),
        ln=True, align="C"
    )
    pdf.ln(4)

    # Dados do Cliente
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(240, 242, 246)
    pdf.cell(0, 7, " 1. DADOS DO CLIENTE", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, limpar_texto(f"Cliente: {cliente}"), ln=True)
    pdf.cell(0, 5, limpar_texto(f"CPF/CNPJ: {documento}  |  Telefone: {telefone}"), ln=True)
    pdf.cell(0, 5, limpar_texto(f"Endereco: {endereco}"), ln=True)
    pdf.ln(4)

    # Dados do Equipamento
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, " 2. EQUIPAMENTO E CHECKLIST", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, limpar_texto(f"Equipamento: {equipamento} (S/N: {serial})"), ln=True)
    
    lista_acessorios = ", ".join(acessorios) if acessorios else "Nenhum"
    pdf.cell(0, 5, limpar_texto(f"Acessorios: {lista_acessorios}"), ln=True)
    
    lista_estado = ", ".join(estado_fisico) if estado_fisico else "Nao informado"
    pdf.cell(0, 5, limpar_texto(f"Estado Fisico: {lista_estado}"), ln=True)
    pdf.ln(2)
    
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(0, 5, "Descricao / Observacoes / Defeito Relatado:", ln=True)
    pdf.set_font("Helvetica", "", 9)
    texto_obs = obs_fisicas if obs_fisicas else "Sem observacoes adicionais."
    pdf.multi_cell(0, 5, limpar_texto(texto_obs))
    pdf.ln(2)
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, limpar_texto(f"Valor Estimado / Total: R$ {valor}"), ln=True)
    pdf.ln(4)

    # Termo de Responsabilidade
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, " 3. TERMO DE RETIRADA E ENTREGA", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 8)
    termo = (
        "Autorizo a movimentacao do equipamento descrito para analise tecnica e manutencao em laboratorio, "
        "declarando estar de acordo com o estado fisico e acessorios listados. "
        "A garantia dos servicos executados e de 90 dias a partir da data de entrega."
    )
    pdf.multi_cell(0, 4, limpar_texto(termo))
    pdf.ln(4)

    # Bloco de Assinaturas
    y_assinatura = pdf.get_y()
    
    # Assinatura do Cliente
    if assinatura_path and os.path.exists(assinatura_path):
        pdf.image(assinatura_path, x=20, y=y_assinatura, w=55)
    
    pdf.line(15, y_assinatura + 15, 85, y_assinatura + 15)
    pdf.set_xy(15, y_assinatura + 16)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(70, 4, limpar_texto(f"Assinatura do Cliente: {cliente}"), ln=False, align="C")

    # Assinatura do Técnico
    pdf.line(125, y_assinatura + 15, 195, y_assinatura + 15)
    pdf.set_xy(125, y_assinatura + 16)
    pdf.cell(70, 4, "Responsavel Tecnico - VILAINFO", ln=True, align="C")

    nome_arquivo = f"OS_{num_os}.pdf"
    pdf.output(nome_arquivo)
    return nome_arquivo

# --- BOTÃO DE GERAÇÃO ---
if st.button("✅ Finalizar e Gerar PDF", type="primary"):
    assinatura_vazia = (
        canvas_result.image_data is None
        or not canvas_result.json_data
        or len(canvas_result.json_data.get("objects", [])) == 0
    )

    if not cliente or not equipamento:
        st.warning("Preencha pelo menos o nome do cliente e o equipamento.")
    elif assinatura_vazia:
        st.warning("Por favor, colete a assinatura do cliente na tela antes de gerar o PDF.")
    else:
        # Converte a assinatura para PNG com fundo branco
        img = Image.fromarray(canvas_result.image_data.astype("uint8"), "RGBA")
        fundo_branco = Image.new("RGBA", img.size, "WHITE")
        fundo_branco.paste(img, (0, 0), img)
        caminho_assinatura = "temp_assinatura.png"
        fundo_branco.convert("RGB").save(caminho_assinatura)

        arquivo_pdf = gerar_pdf(caminho_assinatura)
        
        with open(arquivo_pdf, "rb") as f:
            st.success("Ordem de Serviço gerada com sucesso!")
            st.download_button(
                label="📥 Baixar PDF da OS (VILAINFO)",
                data=f,
                file_name=arquivo_pdf,
                mime="application/pdf"
            )