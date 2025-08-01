# app.py - Flask com SQLAlchemy ORM - Versão Final Corrigida
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from sqlalchemy import func
import traceback

# ========================================
# 1. CONFIGURAÇÃO DA APLICAÇÃO
# ========================================
app = Flask(__name__)

# Configurações essenciais
app.config['SECRET_KEY'] = 'chave-super-secreta-para-sessoes'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog_orm.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar extensões
db = SQLAlchemy(app)

# ========================================
# 2. MODELOS (REPRESENTAM TABELAS)
# ========================================

class Usuario(db.Model):
    """Modelo que representa a tabela de usuários"""
    
    # Configuração da tabela
    __tablename__ = 'usuarios'
    
    # Definição das colunas
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento: um usuário tem muitos posts
    # backref='autor' cria automaticamente post.autor
    # cascade='all, delete-orphan' deleta posts quando usuário é deletado
    posts = db.relationship('Post', backref='autor', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        """Como o objeto aparece quando impresso"""
        return f'<Usuario {self.nome}>'
    
    def to_dict(self):
        """Converte objeto para dicionário (útil para APIs JSON)"""
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'total_posts': len(self.posts)
        }

class Post(db.Model):
    """Modelo que representa a tabela de posts"""
    
    __tablename__ = 'posts'
    
    # Colunas
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Chave estrangeira para relacionamento
    autor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    def __repr__(self):
        return f'<Post {self.titulo}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'conteudo': self.conteudo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'autor': self.autor.nome if self.autor else None,
            'autor_id': self.autor_id
        }

# ========================================
# 3. ROTAS PRINCIPAIS
# ========================================

@app.route('/')
def home():
    """Página inicial com lista de posts"""
    # ORM Query: buscar todos os posts, ordenados por data (mais recente primeiro)
    posts = Post.query.order_by(Post.criado_em.desc()).all()
    return render_template('home.html', posts=posts)

@app.route('/usuarios')
def usuarios():
    """Lista todos os usuários"""
    # ORM Query: todos os usuários ordenados por nome
    usuarios = Usuario.query.order_by(Usuario.nome).all()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/usuario/<int:user_id>')
def perfil_usuario(user_id):
    """Perfil de um usuário específico"""
    # ORM Query: buscar usuário por ID (404 se não encontrar)
    usuario = Usuario.query.get_or_404(user_id)
    
    # Relacionamento automático: usuario.posts já traz todos os posts
    return render_template('perfil_usuario.html', usuario=usuario, posts=usuario.posts)

# ========================================
# 4. CRUD OPERATIONS
# ========================================

@app.route('/novo-usuario', methods=['GET', 'POST'])
def novo_usuario():
    """Criar novo usuário"""
    if request.method == 'POST':
        # Capturar dados do formulário
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')
        
        # Validação básica
        if not all([nome, email, senha]):
            flash('Todos os campos são obrigatórios!', 'error')
            return render_template('novo_usuario.html')
        
        # Verificar se email já existe
        if Usuario.query.filter_by(email=email).first():
            flash('Este email já está cadastrado!', 'error')
            return render_template('novo_usuario.html')
        
        # Criar objeto Usuario
        novo_usuario = Usuario(nome=nome, email=email, senha=senha)
        
        try:
            # Salvar no banco
            db.session.add(novo_usuario)
            db.session.commit()
            
            flash(f'Usuário {nome} criado com sucesso!', 'success')
            return redirect(url_for('usuarios'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao criar usuário: {str(e)}', 'error')
    
    return render_template('novo_usuario.html')

@app.route('/novo-post', methods=['GET', 'POST'])
def novo_post():
    """Criar novo post"""
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        conteudo = request.form.get('conteudo', '').strip()
        autor_id = request.form.get('autor_id')
        
        if not all([titulo, conteudo, autor_id]):
            flash('Todos os campos são obrigatórios!', 'error')
        else:
            # Criar objeto Post
            novo_post = Post(titulo=titulo, conteudo=conteudo, autor_id=int(autor_id))
            
            try:
                db.session.add(novo_post)
                db.session.commit()
                
                flash('Post criado com sucesso!', 'success')
                return redirect(url_for('home'))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao criar post: {str(e)}', 'error')
    
    # Buscar usuários para o dropdown
    usuarios = Usuario.query.order_by(Usuario.nome).all()
    return render_template('novo_post.html', usuarios=usuarios)

@app.route('/editar-post/<int:post_id>', methods=['GET', 'POST'])
def editar_post(post_id):
    """Editar post existente"""
    # Buscar post ou retornar 404
    post = Post.query.get_or_404(post_id)
    
    if request.method == 'POST':
        titulo = request.form.get('titulo', '').strip()
        conteudo = request.form.get('conteudo', '').strip()
        
        if not all([titulo, conteudo]):
            flash('Título e conteúdo são obrigatórios!', 'error')
        else:
            # Atualizar atributos do objeto
            post.titulo = titulo
            post.conteudo = conteudo
            
            try:
                db.session.commit()  # SQLAlchemy detecta mudanças automaticamente
                flash('Post atualizado com sucesso!', 'success')
                return redirect(url_for('home'))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao atualizar: {str(e)}', 'error')
    
    return render_template('editar_post.html', post=post)

@app.route('/deletar-post/<int:post_id>', methods=['POST'])
def deletar_post(post_id):
    """Deletar post"""
    post = Post.query.get_or_404(post_id)
    
    try:
        db.session.delete(post)
        db.session.commit()
        flash('Post deletado com sucesso!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar: {str(e)}', 'error')
    
    return redirect(url_for('home'))

@app.route('/deletar-usuario/<int:user_id>', methods=['POST'])
def deletar_usuario(user_id):
    """Deletar usuário (e todos seus posts devido ao cascade)"""
    usuario = Usuario.query.get_or_404(user_id)
    
    try:
        nome_usuario = usuario.nome
        db.session.delete(usuario)  # Cascade vai deletar posts automaticamente
        db.session.commit()
        
        flash(f'Usuário {nome_usuario} e todos seus posts foram removidos.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar usuário: {str(e)}', 'error')
    
    return redirect(url_for('usuarios'))

# ========================================
# 5. BUSCA E FILTROS
# ========================================

@app.route('/buscar')
def buscar():
    """Buscar posts - formulário e resultados"""
    termo = request.args.get('q', '').strip()
    posts = []
    
    if termo:
        # ORM Query: busca com OR e LIKE
        posts = Post.query.filter(
            db.or_(
                Post.titulo.contains(termo),
                Post.conteudo.contains(termo)
            )
        ).order_by(Post.criado_em.desc()).all()
        
        # Se encontrou resultados, mostra página de resultados
        return render_template('busca_resultado.html', posts=posts, termo=termo)
    
    # Se não tem termo de busca, mostra formulário
    return render_template('buscar.html')

# Rota separada para compatibilidade
@app.route('/busca')
def busca():
    """Rota alternativa para busca"""
    return redirect(url_for('buscar', q=request.args.get('q', '')))

# ========================================
# 6. DEMONSTRAÇÕES E ESTATÍSTICAS
# ========================================

@app.route('/demo-orm')
def demo_orm():
    """Demonstração das funcionalidades ORM"""
    resultados = []
    
    try:
        # Demonstrar diferentes tipos de consulta
        resultados.append("=== CONSULTAS BÁSICAS ===")
        
        # 1. Count
        total_usuarios = Usuario.query.count()
        total_posts = Post.query.count()
        resultados.append(f"Total usuários: {total_usuarios}")
        resultados.append(f"Total posts: {total_posts}")
        
        # 2. Filter simples
        usuarios_joao = Usuario.query.filter(Usuario.nome.contains('João')).all()
        resultados.append(f"Usuários com 'João' no nome: {len(usuarios_joao)}")
        
        # 3. Relacionamento automático
        if usuarios_joao:
            joao = usuarios_joao[0]
            resultados.append(f"{joao.nome} tem {len(joao.posts)} posts")
            
            # Acessar posts através do relacionamento
            for post in joao.posts:
                resultados.append(f"  - Post: {post.titulo}")
        
        # 4. Join automático
        resultados.append("\n=== POSTS COM AUTORES (JOIN AUTOMÁTICO) ===")
        posts_com_autor = Post.query.join(Usuario).all()
        for post in posts_com_autor[:3]:  # Primeiros 3
            resultados.append(f"'{post.titulo}' por {post.autor.nome}")
        
        # 5. Filtros complexos
        resultados.append("\n=== CONSULTAS AVANÇADAS ===")
        
        # Posts dos últimos 30 dias
        um_mes_atras = datetime.utcnow() - timedelta(days=30)
        posts_recentes = Post.query.filter(Post.criado_em >= um_mes_atras).count()
        resultados.append(f"Posts dos últimos 30 dias: {posts_recentes}")
        
        # Usuário com mais posts (versão simples)
        usuarios_com_posts = []
        for usuario in Usuario.query.all():
            total_posts_usuario = len(usuario.posts)
            if total_posts_usuario > 0:
                usuarios_com_posts.append((usuario.nome, total_posts_usuario))
        
        if usuarios_com_posts:
            usuario_mais_ativo = sorted(usuarios_com_posts, key=lambda x: x[1], reverse=True)[0]
            resultados.append(f"Usuário mais ativo: {usuario_mais_ativo[0]} ({usuario_mais_ativo[1]} posts)")
        
    except Exception as e:
        resultados.append(f"Erro na demonstração: {str(e)}")
    
    return render_template('demo_orm.html', resultados=resultados)

@app.route('/estatisticas')
def estatisticas():
    """Página de estatísticas com HTML (não JSON!)"""
    try:
        print("🔍 Iniciando consultas de estatísticas...")
        
        # 1. Contagens básicas
        total_usuarios = Usuario.query.count()
        print(f"✅ Total usuários: {total_usuarios}")
        
        total_posts = Post.query.count()
        print(f"✅ Total posts: {total_posts}")
        
        # 2. Posts recentes (mais simples)
        posts_recentes = 0
        try:
            uma_semana_atras = datetime.utcnow() - timedelta(days=7)
            posts_recentes = Post.query.filter(Post.criado_em >= uma_semana_atras).count()
            print(f"✅ Posts recentes: {posts_recentes}")
        except Exception as e:
            print(f"❌ Erro posts recentes: {e}")
        
        # 3. Usuários ativos (versão mais simples)
        usuarios_ativos = []
        try:
            # Versão mais simples - só usuários que têm posts
            for usuario in Usuario.query.all():
                total_posts_usuario = Post.query.filter_by(autor_id=usuario.id).count()
                if total_posts_usuario > 0:
                    usuarios_ativos.append({
                        'nome': usuario.nome,
                        'total_posts': total_posts_usuario
                    })
            
            # Ordenar por posts (Python em vez de SQL)
            usuarios_ativos = sorted(usuarios_ativos, key=lambda x: x['total_posts'], reverse=True)[:5]
            print(f"✅ Usuários ativos: {len(usuarios_ativos)}")
            
        except Exception as e:
            print(f"❌ Erro usuários ativos: {e}")
            usuarios_ativos = []
        
        # 4. Posts mais longos (simples)
        posts_longos = []
        try:
            todos_posts = Post.query.all()
            posts_longos = sorted(todos_posts, key=lambda p: len(p.conteudo), reverse=True)[:3]
            print(f"✅ Posts longos: {len(posts_longos)}")
        except Exception as e:
            print(f"❌ Erro posts longos: {e}")
        
        stats = {
            'total_usuarios': total_usuarios,
            'total_posts': total_posts,
            'posts_recentes': posts_recentes,
            'usuarios_ativos': usuarios_ativos,
            'posts_longos': posts_longos
        }
        
        print("✅ Estatísticas calculadas com sucesso!")
        print("📄 Renderizando template HTML...")
        return render_template('estatisticas.html', stats=stats)
        
    except Exception as e:
        print(f"❌ ERRO GERAL: {str(e)}")
        traceback.print_exc()
        
        flash(f'Erro ao carregar estatísticas: {str(e)}', 'error')
        return redirect(url_for('home'))

# ========================================
# 7. API JSON
# ========================================

@app.route('/api/usuarios')
def api_usuarios():
    """API: retorna usuários em JSON"""
    usuarios = Usuario.query.all()
    return jsonify({
        'total': len(usuarios),
        'usuarios': [usuario.to_dict() for usuario in usuarios]
    })

@app.route('/api/posts')
def api_posts():
    """API: retorna posts em JSON"""
    posts = Post.query.all()
    return jsonify({
        'total': len(posts),
        'posts': [post.to_dict() for post in posts]
    })

@app.route('/api/usuario/<int:user_id>')
def api_usuario_detalhes(user_id):
    """API: detalhes de um usuário específico"""
    usuario = Usuario.query.get_or_404(user_id)
    return jsonify({
        'usuario': usuario.to_dict(),
        'posts': [post.to_dict() for post in usuario.posts]
    })

# ========================================
# 8. FUNCÕES AUXILIARES
# ========================================

def criar_dados_exemplo():
    """Cria dados de exemplo se o banco estiver vazio"""
    if Usuario.query.count() == 0:
        print("📝 Criando dados de exemplo...")
        
        # Criar usuários de exemplo
        usuarios = [
            Usuario(nome='João Silva', email='joao@email.com', senha='senha123'),
            Usuario(nome='Maria Santos', email='maria@email.com', senha='senha456'),
            Usuario(nome='Pedro Costa', email='pedro@email.com', senha='senha789'),
            Usuario(nome='Ana Lima', email='ana@email.com', senha='senha000')
        ]
        
        for usuario in usuarios:
            db.session.add(usuario)
        
        # Commit para gerar IDs
        db.session.commit()
        
        # Criar posts de exemplo
        posts = [
            Post(titulo='Introdução ao Flask', 
                 conteudo='Flask é um microframework web para Python que permite criar aplicações web de forma rápida e eficiente. Com sua arquitetura simples e flexível, Flask se tornou uma das ferramentas mais populares para desenvolvimento web em Python.', 
                 autor_id=1),
            Post(titulo='SQLAlchemy ORM Explicado', 
                 conteudo='SQLAlchemy é um ORM (Object-Relational Mapping) poderoso que abstrai operações de banco de dados, permitindo trabalhar com objetos Python em vez de SQL puro. Isso torna o desenvolvimento mais rápido e o código mais legível e manutenível.', 
                 autor_id=2),
            Post(titulo='Templates Jinja2 na Prática', 
                 conteudo='Jinja2 é o motor de templates usado pelo Flask, permitindo criar páginas HTML dinâmicas. Com recursos como herança de templates, filtros e estruturas de controle, o Jinja2 facilita a criação de interfaces web robustas.', 
                 autor_id=1),
            Post(titulo='Relacionamentos em ORM', 
                 conteudo='Com SQLAlchemy, podemos definir relacionamentos entre tabelas usando backref e joins automáticos. Isso elimina a necessidade de escrever JOINs manuais e torna o acesso a dados relacionados muito mais simples e intuitivo.', 
                 autor_id=3),
            Post(titulo='APIs RESTful com Flask', 
                 conteudo='Flask facilita a criação de APIs RESTful que retornam dados JSON para aplicações frontend, mobile ou outros serviços. Com decorators simples, podemos criar endpoints que seguem as melhores práticas REST.', 
                 autor_id=4),
            Post(titulo='Deployment de Aplicações Flask', 
                 conteudo='Existem várias opções para fazer deploy de aplicações Flask: Heroku para simplicidade, AWS para escalabilidade, DigitalOcean para controle, ou mesmo servidores VPS tradicionais. Cada opção tem suas vantagens dependendo do tamanho e requisitos do projeto.', 
                 autor_id=2),
            Post(titulo='Segurança em Aplicações Web', 
                 conteudo='Segurança é fundamental em aplicações web. Flask oferece várias ferramentas para proteger aplicações: CSRF protection, secure sessions, password hashing, e muito mais. É importante sempre validar inputs e usar HTTPS em produção.', 
                 autor_id=1),
            Post(titulo='Testes em Flask', 
                 conteudo='Testes automatizados são essenciais para manter a qualidade do código. Flask facilita a criação de testes unitários e de integração, permitindo verificar se todas as funcionalidades estão funcionando corretamente após mudanças no código.', 
                 autor_id=3)
        ]
        
        for post in posts:
            db.session.add(post)
        
        db.session.commit()
        print("✅ Dados de exemplo criados!")

# ========================================
# 9. INICIALIZAÇÃO DA APLICAÇÃO
# ========================================

if __name__ == '__main__':
    print("🔧 Iniciando aplicação Flask + SQLAlchemy...")
    
    # Verificar dependências
    try:
        import flask_sqlalchemy
        print("✅ Flask-SQLAlchemy OK")
    except ImportError:
        print("❌ Flask-SQLAlchemy não encontrado!")
        print("📦 Execute: pip install Flask-SQLAlchemy")
        exit(1)
    
    # Criar contexto da aplicação
    with app.app_context():
        print("🗃️  Criando banco de dados...")
        
        # Criar todas as tabelas definidas nos modelos
        db.create_all()
        
        # Criar dados de exemplo se necessário
        criar_dados_exemplo()
    
    print("\n" + "="*60)
    print("🚀 APLICAÇÃO FLASK + SQLALCHEMY ORM")
    print("="*60)
    print()
    print("📂 ARQUIVOS:")
    print("   • blog_orm.db (banco SQLite)")
    print("   • app.py (aplicação principal)")
    print("   • templates/ (arquivos HTML)")
    print()
    print("🎯 FUNCIONALIDADES:")
    print("   ✅ Modelos ORM (classes Python = tabelas)")
    print("   ✅ Relacionamentos automáticos")
    print("   ✅ CRUD completo (Create, Read, Update, Delete)")
    print("   ✅ Consultas avançadas sem SQL manual")
    print("   ✅ API JSON integrada")
    print("   ✅ Validações e tratamento de erros")
    print("   ✅ Função estatísticas otimizada")
    print()
    print("🌐 ACESSE:")
    print("   • http://127.0.0.1:5000/ (Blog)")
    print("   • http://127.0.0.1:5000/usuarios (Lista usuários)")
    print("   • http://127.0.0.1:5000/novo-usuario (Cadastro)")
    print("   • http://127.0.0.1:5000/novo-post (Novo post)")
    print("   • http://127.0.0.1:5000/demo-orm (Demonstração)")
    print("   • http://127.0.0.1:5000/estatisticas (Stats - CORRIGIDA)")
    print()
    print("🔌 APIs JSON:")
    print("   • http://127.0.0.1:5000/api/usuarios")
    print("   • http://127.0.0.1:5000/api/posts")
    print("   • http://127.0.0.1:5000/api/usuario/1")
    
    app.run(debug=True)