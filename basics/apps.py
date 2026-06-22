from django.apps import AppConfig
import os
import pickle
from django.conf import settings

class BasicsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'basics'
    model_data = None

    def ready(self):
        # Load once and keep it in RAM
        pkl_path = os.path.join(settings.BASE_DIR, 'basics', 'movie_model.pkl')
        if os.path.exists(pkl_path):
            with open(pkl_path, 'rb') as f:
                BasicsConfig.model_data = pickle.load(f)