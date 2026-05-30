from flask import render_template


def error_handlers(app):
    css_url = 'header.css'

    @app.errorhandler(401)
    def internal_error(error):
        return render_template('error.html', css_url=css_url, error_message="Вы не зарегистрированы!"), 403

    @app.errorhandler(403)
    def internal_error(error):
        return render_template('error.html', css_url=css_url, error_message="Вам сюда нельзя! Доступ запрещен..."), 403

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('error.html', css_url=css_url, error_message='Страницы пока не существует'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('error.html', css_url=css_url, error_message="Что-то пошло не так..."), 500
