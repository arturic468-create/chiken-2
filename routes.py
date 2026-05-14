from flask import render_template, request, redirect, url_for
from models import db, ChickenBreed

def register_routes(app):
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/breeds')
    def breeds():
        breeds = ChickenBreed.query.all()
        return render_template('breeds.html', breeds=breeds)

    @app.route('/add_breed', methods=['GET', 'POST'])
    def add_breed():
        error_message = None
        success_message = None

        if request.method == 'POST':
            # Базовая валидация
            if not request.form.get('name'):
                error_message = 'Ошибка: название породы обязательно для заполнения'
            else:
                # Проверяем числовые поля
                try:
                    egg_production = int(request.form['egg_production'])
                    egg_weight = float(request.form['egg_weight'])
                except (ValueError, KeyError):
                    error_message = 'Ошибка в данных: проверьте числовые поля'
                else:
                    # Если валидация прошла, создаём и сохраняем запись
                    new_breed = ChickenBreed(
                name=request.form['name'].strip(),
                origin=request.form.get('origin', '').strip(),
                egg_production=egg_production,
                egg_weight=egg_weight,
                description=request.form.get('description', '').strip(),
                image_url=request.form.get('image_url', '').strip()
            )
            db.session.add(new_breed)
            db.session.commit()
            success_message = 'Порода успешно добавлена в базу данных!'
            return redirect(url_for('breeds'))

        return render_template(
            'add_breed.html',
            error=error_message,
            success=success_message
        )
