import os
import time
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── Configuracao ───────────────────────────────────────────────
LINHAS_POR_CHUNK = 300  # ajuste conforme o tamanho do seu .txt
MODELO_LEVE      = "llama-3.1-8b-instant"
MODELO_ROBUSTO   = "llama-3.3-70b-versatile"

def ler_transcricao(caminho: str) -> str:
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()

# ── Divide o texto em chunks por numero de linhas ──────────────
def dividir_em_chunks(texto: str, linhas_por_chunk: int) -> list[str]:
    linhas = texto.splitlines()
    chunks = []
    for i in range(0, len(linhas), linhas_por_chunk):
        chunk = "\n".join(linhas[i:i + linhas_por_chunk])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

# ── Resume cada chunk individualmente ─────────────────────────
def resumir_chunk(chunk: str, indice: int, total: int) -> str:
    print(f"  Resumindo parte {indice + 1} de {total}...")
    resposta = client.chat.completions.create(
        model=MODELO_LEVE,
        messages=[
            {
                "role": "system",
                "content": (
                    "Voce resume trechos de transcricoes de reuniao. "
                    "Extraia: participantes mencionados, decisoes, tarefas, prazos e topicos discutidos. "
                    "Seja objetivo e preserve todas as informacoes importantes."
                )
            },
            {
                "role": "user",
                "content": f"Resuma este trecho da reuniao:\n\n{chunk}"
            }
        ]
    )
    # Pausa para respeitar o limite de tokens por minuto do Groq
    time.sleep(3)
    return resposta.choices[0].message.content

# ── Junta os resumos e gera a ata final ───────────────────────
def classificar_reuniao(transcricao: str) -> str:
    resposta = client.chat.completions.create(
        model=MODELO_LEVE,
        messages=[
            {
                "role": "system",
                "content": (
                    "Voce classifica reunioes. "
                    "Responda apenas com uma palavra: "
                    "'daily', 'brainstorming' ou 'planejamento'."
                )
            },
            {
                "role": "user",
                "content": f"Classifique esta reuniao:\n\n{transcricao}"
            }
        ]
    )
    return resposta.choices[0].message.content.strip().lower()

def gerar_ata(resumo_consolidado: str, tipo: str) -> str:
    instrucoes = {
        "daily":         "Para cada participante, liste: o que fez, o que vai fazer e impedimentos.",
        "brainstorming": "Liste as ideias geradas, agrupadas por tema.",
        "planejamento":  "Extraia: decisoes tomadas, tarefas com responsavel e prazos.",
    }
    instrucao = instrucoes.get(tipo, "Gere uma ata com decisoes, tarefas e prazos.")

    resposta = client.chat.completions.create(
        model=MODELO_ROBUSTO,
        messages=[
            {
                "role": "system",
                "content": (
                    f"Voce e um assistente especialista em gerar atas de reuniao. {instrucao} "
                    "Use linguagem formal e organize em secoes com titulo em portugues."
                )
            },
            {
                "role": "user",
                "content": (
                    "Com base nos resumos abaixo, gere uma ata estruturada e completa:\n\n"
                    f"{resumo_consolidado}"
                )
            }
        ]
    )
    return resposta.choices[0].message.content

def salvar_ata(ata: str, tipo: str):
    nome_arquivo = f"ata_gerada_{tipo}.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        f.write(f"TIPO DE REUNIAO: {tipo.upper()}\n")
        f.write("=" * 40 + "\n\n")
        f.write(ata)
    print(f"\nAta salva em: {nome_arquivo}")

# ── Execucao principal ─────────────────────────────────────────
if __name__ == "__main__":
    transcricao = ler_transcricao("reuniao.txt")

    linhas = transcricao.splitlines()
    print(f"Total de linhas: {len(linhas)}")

    chunks = dividir_em_chunks(transcricao, LINHAS_POR_CHUNK)
    print(f"Dividido em {len(chunks)} parte(s) de ate {LINHAS_POR_CHUNK} linhas\n")

    # Se o texto e curto o suficiente, processa direto sem chunking
    if len(chunks) == 1:
        print("Texto curto — processando diretamente sem dividir...\n")
        resumo_consolidado = transcricao
    else:
        print("Resumindo cada parte...")
        resumos = [resumir_chunk(c, i, len(chunks)) for i, c in enumerate(chunks)]
        resumo_consolidado = "\n\n---\n\n".join(
            [f"[PARTE {i+1}]\n{r}" for i, r in enumerate(resumos)]
        )
        print(f"\nResumos consolidados ({len(resumos)} partes)\n")

    print("Classificando tipo de reuniao...")
    tipo = classificar_reuniao(resumo_consolidado[:3000])
    print(f"Tipo detectado: {tipo}\n")

    print("Gerando ata estruturada...")
    ata = gerar_ata(resumo_consolidado, tipo)

    print("\n========== ATA GERADA ==========\n")
    print(ata)

    salvar_ata(ata, tipo)