from flask import Flask, jsonify

app = Flask(__name__)

# ========================================
# ROTAS PARA PÁGINAS WEB (retornam HTML)
# ========================================

@app.route('/')
def home():
    # Esta rota retorna uma PÁGINA para humanos verem no navegador
    return '''
    <html>
        <body>
            <h1>Meu Site</h1>
            <p>Bem-vindo ao meu site!</p>
        </body>
    </html>
    '''

@app.route('/contato')
def contato():
    # Outra rota que retorna uma PÁGINA
    return '''
    <html>
        <body>
            <h1>Contato</h1>
            <p>Email: nathan@exemplo.com</p>
        </body>
    </html>
    '''

# ========================================
# ROTAS DE API (retornam dados JSON)
# ========================================

@app.route('/api/usuarios')
def api_usuarios():
    # Esta rota de API retorna DADOS para outros programas consumirem
    usuarios = [
        {"id": 1, "nome": "Nathan", "idade": 25},
        {"id": 2, "nome": "Maria", "idade": 30},
        {"id": 3, "nome": "Pedro", "idade": 28}
    ]
    return jsonify(usuarios)

@app.route('/api/produtos')
def api_produtos():
    # Outra rota de API que retorna dados
    produtos = [
        {"id": 1, "nome": "Notebook", "preco": 2500.00},
        {"id": 2, "nome": "Mouse", "preco": 50.00}
    ]
    return jsonify(produtos)

if __name__ == '__main__':
    print("🌐 PÁGINAS WEB (para humanos):")
    print("   http://127.0.0.1:5000/")
    print("   http://127.0.0.1:5000/contato")
    print()
    print("🔌 API (para programas):")
    print("   http://127.0.0.1:5000/api/usuarios")
    print("   http://127.0.0.1:5000/api/produtos")
    app.run(debug=True)