# app.py - Flask com Banco de Dados SQLite
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, g
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua-chave-secreta-aqui'  # Necessário para flash messages
app.config['DATABASE'] = 'blog.db'

# ========================================
# 1. CONEXÃO COM BANCO DE DADOS
# ========================================

def get_db():
    """
    Obtém conexão com o banco de dados
    g é um objeto que vive durante uma requisição
    """
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    return g.db

def close_db(e=None):
    """Fecha a conexão com o banco"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.teardown_appcontext
def close_db_teardown(error):
    """Fecha conexão automaticamente no final de cada requisição"""
    close_db()

# ========================================
# 2. CRIAÇÃO DAS TABELAS
# ========================================

def init_db():
    """Cria as tabelas do banco de dados"""
    db = get_db()
    
    # Tabela de usuários
    db.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de posts do blog
    db.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            conteudo TEXT NOT NULL,
            autor_id INTEGER NOT NULL,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (autor_id) REFERENCES usuarios (id)
        )
    ''')
    
    # Inserir dados de exemplo (apenas se não existirem)
    usuarios_existentes = db.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0]
    if usuarios_existentes == 0:
        db.execute(
            'INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)',
            ('Nathan Leal', 'nathan@email.com', 'senha123')
        )
        db.execute(
            'INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)',
            ('Maria Santos', 'maria@email.com', 'senha456')
        )
        
        # Posts de exemplo
        db.execute(
            'INSERT INTO posts (titulo, conteudo, autor_id) VALUES (?, ?, ?)',
            ('Primeiro Post', 'Este é o conteúdo do primeiro post do blog!', 1)
        )
        db.execute(
            'INSERT INTO posts (titulo, conteudo, autor_id) VALUES (?, ?, ?)',
            ('Aprendendo Flask', 'Flask é incrível para desenvolvimento web com Python.', 2)
        )
    
    db.commit()

# ========================================
# 3. ROTAS COM OPERAÇÕES DE BANCO
# ========================================

@app.route('/')
def home():
    """Página inicial - Lista todos os posts"""
    db = get_db()
    
    # SELECT com JOIN para pegar nome do autor
    posts = db.execute('''
        SELECT p.id, p.titulo, p.conteudo, p.criado_em, u.nome as autor
        FROM posts p
        JOIN usuarios u ON p.autor_id = u.id
        ORDER BY p.criado_em DESC
    ''').fetchall()
    
    return render_template('blog_home.html', posts=posts)

@app.route('/usuarios')
def listar_usuarios():
    """Lista todos os usuários cadastrados"""
    db = get_db()
    
    # SELECT simples
    usuarios = db.execute(
        'SELECT id, nome, email, criado_em FROM usuarios ORDER BY nome'
    ).fetchall()
    
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/usuario/<int:user_id>')
def perfil_usuario(user_id):
    """Perfil de um usuário específico"""
    db = get_db()
    
    # SELECT com WHERE
    usuario = db.execute(
        'SELECT * FROM usuarios WHERE id = ?', (user_id,)
    ).fetchone()
    
    if usuario is None:
        flash('Usuário não encontrado!', 'error')
        return redirect(url_for('listar_usuarios'))
    
    # Posts deste usuário
    posts_usuario = db.execute(
        'SELECT * FROM posts WHERE autor_id = ? ORDER BY criado_em DESC',
        (user_id,)
    ).fetchall()
    
    return render_template('perfil_usuario.html', 
                         usuario=usuario, 
                         posts=posts_usuario)

# ========================================
# 4. CRIANDO NOVOS REGISTROS
# ========================================

@app.route('/novo-usuario', methods=['GET', 'POST'])
def novo_usuario():
    """Formulário para criar novo usuário"""
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']
        
        # Validação básica
        if not nome or not email or not senha:
            flash('Todos os campos são obrigatórios!', 'error')
            return render_template('novo_usuario.html')
        
        db = get_db()
        
        try:
            # INSERT - criar novo usuário
            db.execute(
                'INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)',
                (nome, email, senha)
            )
            db.commit()
            
            flash(f'Usuário {nome} criado com sucesso!', 'success')
            return redirect(url_for('listar_usuarios'))
            
        except sqlite3.IntegrityError:
            # Email já existe (UNIQUE constraint)
            flash('Este email já está sendo usado!', 'error')
    
    return render_template('novo_usuario.html')

@app.route('/novo-post', methods=['GET', 'POST'])
def novo_post():
    """Formulário para criar novo post"""
    if request.method == 'POST':
        titulo = request.form['titulo']
        conteudo = request.form['conteudo']
        autor_id = request.form['autor_id']
        
        if not titulo or not conteudo or not autor_id:
            flash('Todos os campos são obrigatórios!', 'error')
            return render_template('novo_post.html')
        
        db = get_db()
        
        # INSERT - criar novo post
        db.execute(
            'INSERT INTO posts (titulo, conteudo, autor_id) VALUES (?, ?, ?)',
            (titulo, conteudo, autor_id)
        )
        db.commit()
        
        flash('Post criado com sucesso!', 'success')
        return redirect(url_for('home'))
    
    # Para o formulário, precisamos da lista de usuários
    db = get_db()
    usuarios = db.execute('SELECT id, nome FROM usuarios ORDER BY nome').fetchall()
    
    return render_template('novo_post.html', usuarios=usuarios)

# ========================================
# 5. EDITANDO E DELETANDO
# ========================================

@app.route('/editar-post/<int:post_id>', methods=['GET', 'POST'])
def editar_post(post_id):
    """Editar um post existente"""
    db = get_db()
    
    # Buscar o post
    post = db.execute('SELECT * FROM posts WHERE id = ?', (post_id,)).fetchone()
    
    if post is None:
        flash('Post não encontrado!', 'error')
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        titulo = request.form['titulo']
        conteudo = request.form['conteudo']
        
        if not titulo or not conteudo:
            flash('Título e conteúdo são obrigatórios!', 'error')
        else:
            # UPDATE - atualizar post
            db.execute(
                'UPDATE posts SET titulo = ?, conteudo = ? WHERE id = ?',
                (titulo, conteudo, post_id)
            )
            db.commit()
            
            flash('Post atualizado com sucesso!', 'success')
            return redirect(url_for('home'))
    
    return render_template('editar_post.html', post=post)

@app.route('/deletar-post/<int:post_id>', methods=['POST'])
def deletar_post(post_id):
    """Deletar um post"""
    db = get_db()
    
    # DELETE
    resultado = db.execute('DELETE FROM posts WHERE id = ?', (post_id,))
    
    if resultado.rowcount > 0:
        db.commit()
        flash('Post deletado com sucesso!', 'success')
    else:
        flash('Post não encontrado!', 'error')
    
    return redirect(url_for('home'))

# ========================================
# 6. BUSCA NO BANCO
# ========================================

@app.route('/buscar')
def buscar():
    """Buscar posts por palavra-chave"""
    termo = request.args.get('q', '')
    
    if termo:
        db = get_db()
        
        # SELECT com LIKE (busca parcial)
        posts = db.execute('''
            SELECT p.id, p.titulo, p.conteudo, p.criado_em, u.nome as autor
            FROM posts p
            JOIN usuarios u ON p.autor_id = u.id
            WHERE p.titulo LIKE ? OR p.conteudo LIKE ?
            ORDER BY p.criado_em DESC
        ''', (f'%{termo}%', f'%{termo}%')).fetchall()
        
        return render_template('busca_resultado.html', posts=posts, termo=termo)
    
    return render_template('buscar.html')

# ========================================
# 7. INICIALIZAÇÃO
# ========================================

if __name__ == '__main__':
    # Criar banco se não existir
    with app.app_context():
        init_db()
    
    print("🗃️  Flask com Banco de Dados SQLite")
    print()
    print("📋 OPERAÇÕES implementadas:")
    print("   • CREATE - Criar usuários e posts")
    print("   • READ   - Listar e buscar dados")
    print("   • UPDATE - Editar posts")
    print("   • DELETE - Remover posts")
    print()
    print("🗄️  Arquivo do banco: blog.db")
    print("📊 Tabelas: usuarios, posts")
    print()
    print("🧪 TESTE estas rotas:")
    print("   • http://127.0.0.1:5000/")
    print("   • http://127.0.0.1:5000/usuarios")
    print("   • http://127.0.0.1:5000/novo-usuario")
    print("   • http://127.0.0.1:5000/novo-post")
    print("   • http://127.0.0.1:5000/buscar")
    
    app.run(debug=True)