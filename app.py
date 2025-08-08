import streamlit as st
import cv2 as cv
import numpy as np
from PIL import Image
import io

#Carregar
def carregar_imagem(arquivo):
    img = Image.open(arquivo)
    return np.array(img)

#Rotação
def rotacionar_imagem(img, angulo):
    rows, cols = img.shape[:2] #Pegar somente largura e altura
    center = ((cols-1)/2.0, (rows-1)/2.0)
    angle = angulo
    scale = 1
    m = cv.getRotationMatrix2D(center, angle, scale)
    res = cv.warpAffine(img, m, (cols, rows))
    return res

#Escala
def escalar_imagem(img, escala):
    rows, cols = img.shape[:2]
    novo_rows, novo_cols = int(rows * escala), int(cols * escala)
    res = cv.resize(img, (novo_cols, novo_rows), interpolation=cv.INTER_CUBIC)
    return res

#Cisalhar
def cisalhar_imagem(img, eixo_x, eixo_y):
    rows, cols = img.shape[:2]
    m = np.float32([[1, -eixo_x, 0], [-eixo_y, 1,0], [0,0,1]])
    res = cv.warpPerspective(img, m, (int(cols*1.5), int(rows*1.5)))
    return res

#Brilho
def ajustar_brilho(img, valor_brilho):
    res = cv.add(img, valor_brilho)
    return res

#Contraste
def ajustar_contraste(img, valor_contraste):
    res = cv.convertScaleAbs(img, alpha=valor_contraste)
    return res

#Gama
def ajustar_gama(img, gama):
    inv_gama = 1.0 / gama
    tabela = np.array([((i / 255.0) ** inv_gama) * 255 for i in np.arange(0, 256)]).astype("uint8")
    res = cv.LUT(img, tabela)
    return res

#Negativo
def aplicar_negativo(img):
    res = 255 - img
    return res

# Principal
st.title("KlausBook")
st.write("Escolha uma imagem ou capture na webcam")
fonte_imagem = st.radio("De onde vem a foto?", ("Arquivo", "Webcam"))
imagem = None

# Arquivo ou Cam
if fonte_imagem == "Arquivo":
    arquivo_carregado = st.file_uploader("Escolha uma imagem", type=["jpg", "jpeg", "png"])
    if arquivo_carregado is not None:
        imagem = carregar_imagem(arquivo_carregado)
else:
    imagem_webcam = st.camera_input("Diga X")
    if imagem_webcam is not None:
        imagem = carregar_imagem(imagem_webcam)

# Processar Imagem
if imagem is not None:
    # Converte para BGR (OpenCV usa BGR por padrão)
    if len(imagem.shape) == 3 and imagem.shape[2] == 3:
        imagem = cv.cvtColor(imagem, cv.COLOR_RGB2BGR)
    
    # Sliders para ajustes geométricos
    st.subheader("Ajustes Geométricos")
    angulo = st.slider("Rotação (graus)", -180.0, 180.0, 0.0, step=1.0)
    escala = st.slider("Escala", 0.1, 3.0, 1.0, step=0.1)
    cisalhamento_x = st.slider("Cisalhamento Horizontal", -0.5, 0.5, 0.0, step=0.01)
    cisalhamento_y = st.slider("Cisalhamento Vertical", -0.5, 0.5, 0.0, step=0.01)

    # Sliders para ajustes de intensidade
    st.subheader("Ajustes de Intensidade")
    brilho = st.slider("Brilho", -100.0, 100.0, 0.0, step=1.0)
    contraste = st.slider("Contraste", 0.1, 3.0, 1.0, step=0.1)
    gama = st.slider("Gama", 0.1, 5.0, 1.0, step=0.1)

    # Checkbox para filtro negativo
    aplicar_negativo_check = st.checkbox("Aplicar Filtro Negativo")

    # Aplica as transformações em sequência
    resultado = imagem.copy()
    if angulo != 0:
        resultado = rotacionar_imagem(resultado, angulo)
    if escala != 1.0:
        resultado = escalar_imagem(resultado, escala)
    if cisalhamento_x != 0 or cisalhamento_y != 0:
        resultado = cisalhar_imagem(resultado, cisalhamento_x, cisalhamento_y)
    if brilho != 0:
        resultado = ajustar_brilho(resultado, brilho)
    if contraste != 1.0:
        resultado = ajustar_contraste(resultado, contraste)
    if gama != 1.0:
        resultado = ajustar_gama(resultado, gama)
    if aplicar_negativo_check:
        resultado = aplicar_negativo(resultado)

    # Converte de volta para RGB para exibição
    if len(resultado.shape) == 3 and resultado.shape[2] == 3:
        resultado = cv.cvtColor(resultado, cv.COLOR_BGR2RGB)

    # Exibe as imagens lado a lado
    col1, col2 = st.columns(2)
    with col1:
        st.image(imagem, caption="Imagem Original", use_container_width=True)
    with col2:
        st.image(resultado, caption="Imagem Processada", use_container_width=True)

    # Botão de download
    st.subheader("Baixar Imagem Editada")
    buffer = io.BytesIO()
    imagem_pil = Image.fromarray(resultado)
    imagem_pil.save(buffer, format="PNG")
    st.download_button(
        label="Baixar Imagem",
        data=buffer.getvalue(),
        file_name="imagem_editada.png",
        mime="image/png"
    )