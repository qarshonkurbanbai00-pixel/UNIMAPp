"""Flask Blueprint-терін тіркеу."""


def register_blueprints(app):
    from routes.academic import bp as academic_bp
    from routes.analytics import bp as analytics_bp
    from routes.api import bp as api_bp
    from routes.campus import bp as campus_bp
    from routes.comms import bp as comms_bp
    from routes.main import bp as main_bp
    from routes.studio import bp as studio_bp

    for bp in (main_bp, academic_bp, campus_bp, comms_bp, analytics_bp, studio_bp, api_bp):
        app.register_blueprint(bp)
