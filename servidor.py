from flask import Flask, request, jsonify
from playwright.sync_api import sync_playwright
import os # Adicionado para a configuração da nuvem

app = Flask(__name__)

@app.route('/renovar', methods=['POST'])
def renovar_cliente():
    dados = request.json

    url_painel = dados.get('url_painel')
    login_painel = dados.get('login_painel')
    senha_painel = dados.get('senha_painel')
    usuario_cliente = dados.get('usuario_cliente')

    if not all([url_painel, login_painel, senha_painel, usuario_cliente]):
        return jsonify({"erro": "Dados incompletos!"}), 400

    print(f"✅ SINAL RECEBIDO! Iniciando processo para: {usuario_cliente}")

    try:
        with sync_playwright() as p:
            # --- MODO NUVEM ATIVADO (headless=True) ---
            navegador = p.chromium.launch(
                headless=True, 
                args=["--disable-blink-features=AutomationControlled"]
            ) 
            contexto = navegador.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            pagina = contexto.new_page()

            print(f"-> Acessando o painel: {url_painel}")
            pagina.goto(url_painel)
            
            pagina.wait_for_selector('input[type="text"]', timeout=10000)

            print("-> Preenchendo os dados de login...")
            pagina.locator('input[type="text"]').fill(login_painel)
            pagina.wait_for_timeout(500)
            pagina.locator('input[type="password"]').fill(senha_painel)

            print("-> Clicando no botão Continuar...")
            pagina.locator('button:has-text("Continuar")').click()

            print("-> Aguardando o painel carregar e verificando se o aviso vai pular...")
            try:
                aviso = pagina.locator('#noticeModal')
                aviso.wait_for(state="visible", timeout=8000)
                aviso.locator('button.btn-close').click()
                pagina.wait_for_timeout(2000)
            except Exception:
                print("-> Nenhum aviso apareceu a tempo. Seguindo em frente...")
            
            print("-> Acessando o menu de Clientes pelo link invisível...")
            pagina.wait_for_timeout(2000)
            pagina.locator('a[href="#/customers"]').first.click(force=True)
            
            print(f"-> Pesquisando o cliente: {usuario_cliente}...")
            pagina.wait_for_timeout(2000)
            campo_pesquisa = pagina.locator('input.form-control.form-control-solid.ps-15')
            
            campo_pesquisa.click(force=True)
            campo_pesquisa.fill(usuario_cliente)
            campo_pesquisa.press("Enter")
            
            print("-> Aguardando o sistema filtrar o cliente...")
            pagina.wait_for_timeout(3000)

            print("-> Clicando no botão amarelo de Renovar (1º Clique)...")
            botao_renovar = pagina.locator('button.btn-warning').first
            botao_renovar.wait_for(state="visible", timeout=10000)
            botao_renovar.click()

            print("-> Aguardando a animação da janela de confirmação abrir...")
            pagina.wait_for_timeout(3000) 

            print("-> Procurando APENAS o botão azul de confirmação visível na tela...")
            botao_final = pagina.locator('button.btn-primary:has-text("Renovar"):visible')
            
            print("-> Puxando a tela para baixo (se necessário)...")
            botao_final.scroll_into_view_if_needed()
            pagina.wait_for_timeout(1000) 
            
            print("-> Dando o clique final (2º Clique) para confirmar a renovação!")
            botao_final.click()

            print("-> 🎉 RENOVAÇÃO CONCLUÍDA COM SUCESSO! Fechando o navegador...")
            pagina.wait_for_timeout(5000)
            
            print("-> Fechando navegador.")
            navegador.close()

        return jsonify({"status": "sucesso", "mensagem": "Cliente renovado com sucesso!"}), 200

    except Exception as e:
        print(f"❌ Erro durante a navegação: {e}")
        return jsonify({"erro": str(e)}), 500

# --- CONFIGURAÇÃO DE REDE PARA A NUVEM ---
if __name__ == '__main__':
    porta = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=porta)