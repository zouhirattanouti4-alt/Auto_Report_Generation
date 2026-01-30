import os
import google.generativeai as genai

# Configurer la clé API
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', 'AIzaSyAmb5GjCYojdZ_Yrnn_vnDs-1zxepA7FWY'))

# Lister les modèles disponibles
models = genai.list_models()
print("Modèles disponibles pour votre clé API :")
for m in models['models']:
    print("-", m['name'])
