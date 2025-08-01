# app.py - Flask com Templates
from flask import Flask, render_template, request
from datetime import datetime

app = Flask(__name__)

# ========================================
# CONCEITO 1: Template básico
# ========================================
@app.route('/')
def home():
    """
    render_template() busca arquivos HTML na pasta 'templates'
    """
    return render_template('home.html')

# ========================================
# CONCEITO 2: Passando dados para templates
# ========================================
@app.route('/usuario/<nome>')
def perfil(nome):
    """
    Podemos passar variáveis para o template
    """
    usuario_info = {
        'nome': nome,
        'idade': 25,
        'cidade': 'Lisbon',
        'hobbies': ['programação', 'leitura', 'esporte']
    }
    
    return render_template('perfil.html', 
                         usuario=usuario_info,
                         titulo=f'Perfil de {nome}',
                         agora=datetime.now())

# ========================================
# CONCEITO 3: Lista de dados dinâmicos
# ========================================
@app.route('/produtos')
def produtos():
    """
    Simulando dados que viriam de um banco de dados
    """
    lista_produtos = [
        {'id': 1, 'nome': 'Notebook', 'preco': 2500.00, 'categoria': 'Eletrônicos'},
        {'id': 2, 'nome': 'Mouse', 'preco': 50.00, 'categoria': 'Acessórios'},
        {'id': 3, 'nome': 'Teclado', 'preco': 150.00, 'categoria': 'Acessórios'},
        {'id': 4, 'nome': 'Monitor', 'preco': 800.00, 'categoria': 'Eletrônicos'},
    ]
    
    return render_template('produtos.html', 
                         produtos=lista_produtos,
                         total_produtos=len(lista_produtos))

# ========================================
# CONCEITO 4: Formulários com templates
# ========================================
@app.route('/contato', methods=['GET', 'POST'])
def contato():
    """
    GET: Mostra o formulário
    POST: Processa os dados enviados
    """
    if request.method == 'POST':
        # Dados enviados pelo formulário
        dados_contato = {
            'nome': request.form['nome'],
            'email': request.form['email'],
            'mensagem': request.form['mensagem'],
            'enviado_em': datetime.now().strftime('%d/%m/%Y %H:%M')
        }
        
        # Renderiza template de confirmação
        return render_template('contato_sucesso.html', dados=dados_contato)
    
    # Se for GET, mostra o formulário
    return render_template('contato.html')

# ========================================
# CONCEITO 5: Template com condicionais
# ========================================
@app.route('/dashboard')
def dashboard():
    """
    Template que muda baseado em condições
    """
    estatisticas = {
        'vendas_hoje': 1500.00,
        'pedidos_pendentes': 5,
        'usuarios_online': 23,
        'estoque_baixo': True,
        'produtos_estoque_baixo': ['Mouse', 'Teclado']
    }
    
    return render_template('dashboard.html', stats=estatisticas)

if __name__ == '__main__':
    print("🎨 Flask com Templates - Jinja2")
    print()
    print("📁 ESTRUTURA necessária:")
    print("   projeto/")
    print("   ├── app.py")
    print("   └── templates/")
    print("       ├── base.html")
    print("       ├── home.html")
    print("       ├── perfil.html")
    print("       ├── produtos.html")
    print("       ├── contato.html")
    print("       ├── contato_sucesso.html")
    print("       └── dashboard.html")
    print()
    print("🧪 TESTE estas rotas:")
    print("   • http://127.0.0.1:5000/")
    print("   • http://127.0.0.1:5000/usuario/nathan")
    print("   • http://127.0.0.1:5000/produtos")
    print("   • http://127.0.0.1:5000/contato")
    print("   • http://127.0.0.1:5000/dashboard")
    
    app.run(debug=True)