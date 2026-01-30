"""
Script de test pour vérifier que tout est bien installé
"""

import sys
import subprocess

def check_command(command, package_name=None):
    """Vérifie si une commande est disponible"""
    try:
        result = subprocess.run(
            [command, '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f" {command} est installé")
        return True
    except FileNotFoundError:
        print(f" {command} n'est PAS installé")
        if package_name:
            print(f"   → Installez-le avec: {package_name}")
        return False
    except Exception as e:
        print(f"  Erreur lors de la vérification de {command}: {e}")
        return False

def check_python_module(module_name):
    """Vérifie si un module Python est installé"""
    try:
        __import__(module_name)
        print(f" Module Python '{module_name}' est installé")
        return True
    except ImportError:
        print(f" Module Python '{module_name}' n'est PAS installé")
        print(f"   → Installez-le avec: pip install {module_name}")
        return False

def main():
    print("=" * 60)
    print("VÉRIFICATION DE L'ENVIRONNEMENT")
    print("=" * 60)
    
    all_ok = True
    
    print("\n1. Vérification de Python:")
    print(f"   Version Python: {sys.version}")
    if sys.version_info < (3, 7):
        print("     Python 3.7+ est recommandé")
        all_ok = False
    else:
        print("    Version Python OK")
    
    print("\n2. Vérification de pdflatex (LaTeX):")
    if not check_command('pdflatex', 'sudo apt install texlive-latex-base'):
        all_ok = False
    
    print("\n3. Vérification des modules Python:")
    modules = ['flask', 'flask_cors', 'google.generativeai']
    for module in modules:
        if not check_python_module(module):
            all_ok = False
    
    print("\n4. Vérification de la configuration:")
    import os
    api_key = os.environ.get('GEMINI_API_KEY')
    if api_key and api_key != 'VOTRE_CLE_API':
        print(" Clé API Gemini configurée (variable d'environnement)")
    else:
        print("  Clé API Gemini non configurée dans l'environnement")
        print("   → Vous devrez la configurer dans server.py ou comme variable d'env")
    
    print("\n" + "=" * 60)
    if all_ok:
        print(" TOUT EST PRÊT! Vous pouvez lancer le serveur:")
        print("   python3 server.py")
    else:
        print(" Des éléments manquent. Consultez les messages ci-dessus.")
        print("   Installez les dépendances manquantes puis réessayez.")
    print("=" * 60)

if __name__ == '__main__':
    main()
