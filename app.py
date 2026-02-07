import os
import shutil
import subprocess
from flask import Flask, request, render_template_string, send_file, jsonify

app = Flask(__name__)

# Configurações de pastas
UPLOAD_FOLDER = 'uploads'
EXTRACT_FOLDER = 'extracted'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

# HTML Embutido
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>APK Decompiler Pro</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #121212; color: white; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .container { background: #1e1e1e; padding: 2rem; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,0.5); width: 400px; text-align: center; }
        h1 { color: #00cf81; margin-bottom: 1.5rem; }
        input[type="file"] { margin-bottom: 1rem; color: #ccc; }
        button { background: #00cf81; color: black; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-weight: bold; width: 100%; transition: 0.3s; }
        button:hover { background: #00a566; }
        button:disabled { background: #555; cursor: not-allowed; }
        #status { margin-top: 1.5rem; font-size: 0.9rem; color: #aaa; }
        .download-btn { display: none; margin-top: 1rem; background: #3498db; color: white; text-decoration: none; padding: 10px; border-radius: 5px; display: block; }
        .loader { border: 4px solid #f3f3f3; border-top: 4px solid #00cf81; border-radius: 50%; width: 30px; height: 30px; animation: spin 2s linear infinite; display: none; margin: 10px auto; }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <div class="container">
        <h1>APK Reverse</h1>
        <p>Extraia Java, Smali, XML e Resourses</p>
        <input type="file" id="apkFile" accept=".apk">
        <button onclick="uploadFile()" id="btnUpload">Descompilar APK</button>
        
        <div class="loader" id="loader"></div>
        <div id="status"></div>
        <div id="downloadArea"></div>
    </div>

    <script>
        async function uploadFile() {
            const fileInput = document.getElementById('apkFile');
            const btn = document.getElementById('btnUpload');
            const status = document.getElementById('status');
            const loader = document.getElementById('loader');
            const downloadArea = document.getElementById('downloadArea');

            if (!fileInput.files[0]) { alert("Selecione um APK!"); return; }

            const formData = new FormData();
            formData.append('apk_file', fileInput.files[0]);

            btn.disabled = true;
            status.innerText = "Enviando e processando... Isso pode levar alguns minutos.";
            loader.style.display = "block";
            downloadArea.innerHTML = "";

            try {
                const response = await fetch('/upload', { method: 'POST', body: formData });
                const data = await response.json();

                if (data.download_link) {
                    status.innerText = "Concluído com sucesso!";
                    downloadArea.innerHTML = `<a href="${data.download_link}" class="download-btn" style="background:#3498db; color:white; text-decoration:none; display:block; padding:10px; border-radius:5px; margin-top:10px;">Baixar Código Extraído (.zip)</a>`;
                } else {
                    status.innerText = "Erro: " + data.error;
                }
            } catch (err) {
                status.innerText = "Erro ao processar arquivo.";
            } finally {
                btn.disabled = false;
                loader.style.display = "none";
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/upload', methods=['POST'])
def upload_apk():
    if 'apk_file' not in request.files:
        return jsonify({"error": "Nenhum arquivo enviado"}), 400
    
    file = request.files['apk_file']
    if file.filename == '':
        return jsonify({"error": "Nome de arquivo vazio"}), 400

    # Salvar APK
    apk_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(apk_path)
    
    # Nome da pasta de saída
    folder_name = file.filename.replace('.apk', '')
    output_path = os.path.join(EXTRACT_FOLDER, folder_name)
    
    try:
        # COMANDO JADX: -d (diretório de saída), --export-gradle (para tentar criar projeto Android Studio)
        # Se o JADX não estiver no PATH, você precisará indicar o caminho completo
        subprocess.run(['jadx', '-d', output_path, apk_path], check=True)
        
        # Compactar resultado
        zip_name = shutil.make_archive(output_path, 'zip', output_path)
        
        return jsonify({
            "status": "success",
            "download_link": f"/download/{os.path.basename(zip_name)}"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/download/<filename>')
def download(filename):
    return send_file(os.path.join(EXTRACT_FOLDER, filename), as_attachment=True)

if __name__ == '__main__':
    # Porta padrão para o Render é a 10000 ou definida pelo ambiente
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
