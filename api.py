from flask import Flask, request, jsonify
from flask_cors import CORS
from gerar_ata import classificar_reuniao, gerar_ata  # usa seu código atual

app = Flask(__name__)
CORS(app)  # libera chamadas do Flutter (localhost)

@app.route("/gerar-ata", methods=["POST"])
def gerar_ata_endpoint():
    dados = request.json
    transcricao = dados.get("transcricao", "")

    if not transcricao.strip():
        return jsonify({"erro": "Transcricao vazia"}), 400

    # Aqui você pode usar o fluxo com chunking:
    tipo = classificar_reuniao(transcricao)
    ata = gerar_ata(transcricao, tipo)

    return jsonify({"tipo": tipo, "ata": ata})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)