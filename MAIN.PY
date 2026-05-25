import streamlit as st
import requests
import random
import html

# ── Configuração da página ───────────────────
st.set_page_config(page_title="Quiz Python", page_icon="🎯")
st.title("🎯 Quiz com Python")
st.caption("Powered by Open Trivia Database")

# ── Sidebar: configurações do quiz ───────────
st.sidebar.header("⚙️ Configurações")

quantidade = st.sidebar.slider("Número de perguntas", 3, 10, 5)

categoria = st.sidebar.selectbox("Categoria", [
    ("Geral",        9),
    ("Filmes",      11),
    ("Computação",  18),
    ("Esportes",    21),
    ("História",    23),
], format_func=lambda x: x[0])

dificuldade = st.sidebar.selectbox("Dificuldade", ["easy", "medium", "hard"])

def buscar_perguntas(quantidade, categoria_id, dificuldade):
    url = "https://opentdb.com/api.php"
    params = {
        "amount"     : quantidade,
        "category"   : categoria_id,
        "difficulty" : dificuldade,
        "type"       : "multiple",
    }
    resposta = requests.get(url, params=params)
    return resposta.json()["results"]

def montar_alternativas(pergunta):
    correta = pergunta["correct_answer"]
    erradas = pergunta["incorrect_answers"]
    alternativas = [correta] + erradas
    random.shuffle(alternativas)
    return alternativas

# ── Botão para iniciar / reiniciar ───────────
if st.sidebar.button("🚀 Iniciar Quiz"):
    st.session_state["perguntas"] = buscar_perguntas(quantidade, categoria[1], dificuldade)
    st.session_state["respostas"] = {}
    st.session_state["finalizado"] = False
    # Gerar alternativas uma única vez para não embaralhar ao clicar no radio
    for i, p in enumerate(st.session_state["perguntas"]):
        st.session_state[f"alt_{i}"] = montar_alternativas(p)

if "perguntas" not in st.session_state or not st.session_state["perguntas"]:
    st.info("Configure o quiz na barra lateral e clique em **Iniciar Quiz**.")
    st.stop()

perguntas = st.session_state["perguntas"]
respostas = st.session_state["respostas"]

for i, pergunta in enumerate(perguntas):
    texto = html.unescape(pergunta["question"])
    alternativas = [html.unescape(a) for a in st.session_state[f"alt_{i}"]]

    st.subheader(f"Pergunta {i + 1} de {len(perguntas)}")
    st.write(texto)

    # TODO 3: Exibir alternativas
    respostas[i] = st.radio("Escolha:", options=alternativas, key=f"q{i}", index=None)
    st.divider()

if st.button("✅ Ver resultado"):
    corretas = 0
    for i, pergunta in enumerate(perguntas):
        gabarito = html.unescape(pergunta["correct_answer"])
        escolha = respostas.get(i)

        if escolha == gabarito:
            corretas += 1
            st.success(f"✅ Pergunta {i+1}: correto!")
        else:
            st.error(f"❌ Pergunta {i+1}: errado — era **{gabarito}**")

    # TODO 4: Placar e Mensagem
    st.metric("Pontuação", f"{corretas}/{len(perguntas)}")
    if corretas == len(perguntas):
        st.balloons()
        st.success("Excelente! Você manja muito!")
    elif corretas >= len(perguntas) / 2:
        st.info("Bom trabalho!")
    else:
        st.warning("Pode melhorar, tente de novo!")
