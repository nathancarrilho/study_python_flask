# app.py
from flask import Flask

# Cria uma instância da aplicação Flask
app = Flask(__name__)

# Define uma rota para a página inicial
@app.route('/')
def home():
    return '<h1>Olá, mundo! Esta é minha primeira aplicação Flask!</h1>'

# Define uma segunda rota
@app.route('/sobre')
def sobre():
    return '<h1>Sobre Mim</h1><p>Estou aprendendo Flask para me tornar o melhor programador do mundo!</p>'

# Executa a aplicação apenas se este arquivo for executado diretamente
if __name__ == '__main__':
    app.run(debug=True)