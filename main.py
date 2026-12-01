#Projeto de site para estoques com Flask

#O que falta: aplicar o login required, 

#Importações
from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from models import User, Stack, Product
from db import db

#Inicializações
app = Flask(__name__) #Define quem é o "app", aqui no caso é "ele mesmo"
login_manager = LoginManager() #Guarda o gerenciador de login em "login_manager"
login_manager.init_app(app) #Inicia o gerenciador de login quando o app inicia

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.db' #Acessa as configurações do sql alchemy e define onde o db vai ser salvo
db.init_app(app) #Cria o db assim que o app inicia

app.secret_key = 'temporary_key' #Chave temporaria

@login_manager.user_loader #Salva o id do usuario na sessão
def load_user(user_id):
    return User.query.get(int(user_id))


#Rotas Principais___________________________________
@app.route('/') #Pagina de inicio
def Begin():
    return render_template('begin.html')

@app.route('/dashboard', methods=['GET', 'POST']) #Pagina principal
def Dashboard():
    current_stack_id = current_user.stack_id #Salva o id do estoque
    actual_list = Product.query.filter_by(stack_id=current_stack_id).all() #Carrega os produtos e os salva em actual_list
    actual_stack = Stack.query.filter_by(id=current_stack_id).first() #Carrega as informações do estoque (atraves do id salvo)

    if request.method == 'GET':
        return render_template('dashboard.html', stack_id=current_stack_id, actual_list=actual_list, stack_name=actual_stack)

    elif request.method == 'POST':
        name = request.form['nameForm']
        price = request.form['priceForm']
        amount = request.form['amountForm']
        print("Ola papito,", name, price, amount)
        
        return render_template('dashboard.html', stack_id=current_stack_id, actual_list=actual_list, stack_name=actual_stack)
        

@app.route('/newproduct', methods=['GET', 'POST']) #Cadastro de novos produtos
def NewProduct():
    if request.method == 'GET':
        return render_template('newproduct.html')
    else:
        name = request.form['nameForm']
        price = request.form['priceForm']
        amount = request.form['amountForm']
        stack_id = current_user.stack_id

        new_product = Product(name=name, price=price, amount=amount, stack_id=stack_id)
        db.session.add(new_product)
        db.session.commit()

        return redirect(url_for('Dashboard'))


@app.route('/newstack', methods=['GET', 'POST']) #Cadastro de um novo estoque
def NewStack():
    if request.method == 'GET':
        return render_template('newstack.html')
    elif request.method == 'POST':
        name = request.form['nameForm']
        code = request.form['codeForm']
        new_stack = Stack.query.filter_by(code=code).first() #Salva a instancia do estoque especifico do codigo
        if not new_stack: #Caso não exista um estoque com o codigo digitado
            #Cria um estoque
            stack = Stack(code=code, name=name)
            db.session.add(stack)
            db.session.commit()

            #Relaciona o id do estoque ao usuario
            current_user.stack_id = stack.id
            db.session.commit()
            return redirect(url_for('Dashboard'))
        else: #Caso exista um estoque com o codigo digitado
            #Relaciona o id do estoque ao usuario
            current_user.stack_id = stack.id
            db.session.commit()
            return redirect(url_for('Dashboard'))


#Login e SignUp__________________________________________
@app.route('/login', methods=['GET', 'POST']) #Pagina de Login
def Login():
    if request.method == 'GET':
        return render_template('login.html')
    elif request.method == 'POST':
        name = request.form['nameForm']
        password = request.form['passForm']
        user_login = db.session.query(User).filter_by(name=name, password=password).first()
        if not user_login:
            return "Erro de Login" #Mudar isso (criar um aviso de erro)
        else:
            login_user(user_login)
            return redirect(url_for('Dashboard'))

@app.route('/signup', methods=['GET', 'POST']) #Pagina de Cadastro
def Signup():
    if request.method == 'GET':
        return render_template('signup.html')
    elif request.method == 'POST':
        #Guarda o nome e a senha em "name" e "password"
        name = request.form['nameForm']
        password = request.form['passForm']

        #Guada o codigo em "code" e verifica se há uma tabela com o mesmo codigo
        code = request.form['codeForm']
        if not code:
            new_user = User(name=name, password=password)
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
        else:
            stack = Stack.query.filter_by(code=code).first()
            if not stack:
                #Cria uma instancia do usuario e a guarda em "new_user" depois adiciona essa instancia no banco de dados
                new_user = User(name=name, password=password)
                db.session.add(new_user)
                db.session.commit()
                login_user(new_user)
            else:
                new_user = User(name=name, password=password, stack_id=stack.id)
                db.session.add(new_user)
                db.session.commit()
                login_user(new_user)

    return redirect(url_for('Dashboard'))

@app.route('/account', methods=['GET', 'POST']) #Pagina com as informações
def Account():
    name = current_user.name
    if request.method == 'GET':
        return render_template('account.html', name=name)
    else:
        name = request.form['nameForm']
        password = request.form['passForm']

        current_user.name = name
        current_user.password = password
        db.session.commit()

        return redirect(url_for('Dashboard'))

@app.route('/logout')
def LogOut():
    logout_user()
    return redirect(url_for('Begin'))

@app.route('/editaccount', methods=['GET', 'POST'])
def EditAccount():

    if request.method == 'GET':
        return render_template('editaccount.html')
    else:
        name = request.form['nameForm']
        password = request.form['passForm']

        current_user.name = name
        current_user.password = password
        db.session.commit()

        return redirect(url_for('Account'))



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)