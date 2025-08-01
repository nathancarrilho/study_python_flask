# app.py - Expandindo nosso conhecimento passo a passo
from flask import Flask, request

app = Flask(__name__)

# ========================================
# CONCEITO 1: Rotas básicas (já sabemos isso)
# ========================================
@app.route('/')
def home():
    return 'Página inicial - já sabemos fazer isso!'

# ========================================
# CONCEITO 2: Rotas com parâmetros (NOVO!)
# ========================================
@app.route('/usuario/<nome>')
def perfil_usuario(nome):
    """
    <nome> é um parâmetro da URL
    Se alguém acessar /usuario/nathan, nome = "nathan"
    """
    return f'Olá, {nome}! Este é seu perfil.'

@app.route('/produto/<int:id>')
def detalhes_produto(id):
    """
    <int:id> força o parâmetro a ser um número inteiro
    /produto/123 → id = 123 (número)
    /produto/abc → erro 404
    """
    return f'Detalhes do produto número {id}'

# ========================================
# CONCEITO 3: Diferentes métodos HTTP (NOVO!)
# ========================================
@app.route('/contato', methods=['GET'])
def mostrar_formulario():
    """
    GET = quando alguém quer VER a página
    """
    return '''
    <h2>Formulário de Contato</h2>
    <form method="POST" action="/contato">
        <p>Nome: <input type="text" name="nome"></p>
        <p>Email: <input type="email" name="email"></p>
        <p>Mensagem: <textarea name="mensagem"></textarea></p>
        <button type="submit">Enviar</button>
    </form>
    '''

@app.route('/contato', methods=['POST'])
def processar_formulario():
    """
    POST = quando alguém quer ENVIAR dados
    Mesma rota (/contato) mas método diferente!
    """
    # request.form pega os dados enviados pelo formulário
    nome = request.form['nome']
    email = request.form['email']
    mensagem = request.form['mensagem']
    
    return f'''
    <h2>Mensagem Recebida!</h2>
    <p><strong>Nome:</strong> {nome}</p>
    <p><strong>Email:</strong> {email}</p>
    <p><strong>Mensagem:</strong> {mensagem}</p>
    <a href="/contato">Enviar outra mensagem</a>
    '''

# ========================================
# CONCEITO 4: Retornando JSON (para APIs)
# ========================================
@app.route('/api/usuario/<nome>')
def api_usuario(nome):
    """
    Em vez de retornar HTML, retornamos dados (JSON)
    Útil para apps mobile, JavaScript, etc.
    """
    usuario_dados = {
        'nome': nome,
        'idade': 25,
        'cidade': 'Lisboa',
        'ativo': True
    }
    return usuario_dados  # Flask automaticamente converte para JSON

# ========================================
# CONCEITO 5: Recebendo dados JSON
# ========================================
@app.route('/api/criar-usuario', methods=['POST'])
def criar_usuario():
    """
    Recebe dados JSON (como um app mobile enviaria)
    """
    # request.get_json() pega dados JSON enviados
    dados = request.get_json()
    
    # Verificar se os dados necessários foram enviados
    if not dados or 'nome' not in dados:
        return {'erro': 'Nome é obrigatório'}, 400
    
    # Simular criação do usuário
    novo_usuario = {
        'id': 123,
        'nome': dados['nome'],
        'email': dados.get('email', 'não informado'),
        'status': 'criado com sucesso'
    }
    
    return novo_usuario, 201  # 201 = Created

if __name__ == '__main__':
    print("🎓 Aprendendo Flask - Passo a Passo")
    print()
    print("📖 CONCEITOS NOVOS nesta versão:")
    print("   1. Parâmetros na URL: /usuario/<nome>")
    print("   2. Diferentes tipos: /produto/<int:id>") 
    print("   3. Métodos HTTP: GET vs POST")
    print("   4. Formulários HTML")
    print("   5. APIs que retornam JSON")
    print("   6. Recebendo dados JSON")
    print()
    print("🧪 TESTE estas URLs:")
    print("   • http://127.0.0.1:5000/usuario/nathan")
    print("   • http://127.0.0.1:5000/produto/123")
    print("   • http://127.0.0.1:5000/contato")
    print("   • http://127.0.0.1:5000/api/usuario/maria")
    print()
    print("🔧 Para testar API com JSON:")
    print('   curl -X POST http://127.0.0.1:5000/api/criar-usuario \\')
    print('        -H "Content-Type: application/json" \\')
    print('        -d \'{"nome": "Ana", "email": "ana@teste.com"}\'')
    
    app.run(debug=True)