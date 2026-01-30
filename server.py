"""
Serveur Flask pour le générateur de rapports de stage
"""

import os
import subprocess
import tempfile
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import google.generativeai as genai
from pathlib import Path

app = Flask(__name__, static_folder='.')
CORS(app)


GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyAma8sv3_yXGSjntB_6mSLd8xTwHpCNX44')
genai.configure(api_key=GEMINI_API_KEY)

OUTPUT_DIR = Path('./output')
OUTPUT_DIR.mkdir(exist_ok=True)

def generer_code_latex(nom, entreprise, poste, duree, encadrant, description):
    """
    Utilise Gemini pour générer le code LaTeX du rapport de stage
    """
    
    prompt = f"""Génère un code LaTeX complet et professionnel pour un rapport de stage avec les informations suivantes:

- Nom de l'étudiant: {nom}
- Entreprise: {entreprise}
- Poste: {poste}
- Durée: {duree}
- Encadrant: {encadrant}
- Description: {description}

Le rapport doit contenir:
1. Une page de garde professionnelle avec le nom, l'entreprise, le poste et la durée
2. Une table des matières
3. Une section "Introduction" qui présente le contexte du stage
4. Une section "Présentation de l'entreprise" 
5. Une section "Missions et activités" basée sur la description fournie
6. Une section "Compétences acquises"
7. Une section "Conclusion"
8. Éventuellement une section "Remerciements"

Le code doit:
- Être en français
- Utiliser documentclass article ou report
- Être compilable directement avec pdflatex
- Utiliser des packages standards (inputenc, fontenc, babel, geometry, hyperref, etc.)
- Avoir une mise en page professionnelle
- Être complet (de \\documentclass à \\end{{document}})

Retourne UNIQUEMENT le code LaTeX, sans aucune explication ni commentaire avant ou après le code."""

    try:
        model = genai.GenerativeModel('gemini-2.5-flash-lite')
        response = model.generate_content(prompt)
        
        latex_code = response.text.strip()
        
        if latex_code.startswith('```latex'):
            latex_code = latex_code[8:]
        elif latex_code.startswith('```'):
            latex_code = latex_code[3:]
        
        if latex_code.endswith('```'):
            latex_code = latex_code[:-3]
        
        return latex_code.strip()
    
    except Exception as e:
        print(f"Erreur lors de la génération avec Gemini: {e}")
        raise


def compiler_latex_vers_pdf(latex_code):
    """
    Compile le code LaTeX en PDF en utilisant pdflatex
    """
    
    with tempfile.TemporaryDirectory() as temp_dir:
        tex_file = os.path.join(temp_dir, 'rapport.tex')
        pdf_file = os.path.join(temp_dir, 'rapport.pdf')
        
        with open(tex_file, 'w', encoding='utf-8') as f:
            f.write(latex_code)
        
        try:
            for _ in range(2):
                result = subprocess.run(
                    ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'rapport.tex'],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode != 0:
                    print("Erreur pdflatex:")
                    print(result.stdout)
                    print(result.stderr)
                    raise Exception(f"Erreur de compilation LaTeX: {result.stderr}")
            
            if not os.path.exists(pdf_file):
                raise Exception("Le fichier PDF n'a pas été généré")
            
            output_pdf_path = OUTPUT_DIR / 'rapport_stage.pdf'
            with open(pdf_file, 'rb') as f_in:
                with open(output_pdf_path, 'wb') as f_out:
                    f_out.write(f_in.read())
            
            return str(output_pdf_path)
        
        except subprocess.TimeoutExpired:
            raise Exception("Timeout lors de la compilation LaTeX")
        except Exception as e:
            print(f"Erreur lors de la compilation: {e}")
            raise


@app.route('/')
def index():
    """Servir la page HTML principale"""
    return send_from_directory('.', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Servir les fichiers statiques (CSS, JS)"""
    return send_from_directory('.', path)


@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """
    Endpoint pour générer le rapport de stage
    """
    try:
        data = request.get_json()
        
        nom = data.get('nom')
        entreprise = data.get('entreprise')
        poste = data.get('poste')
        duree = data.get('duree')
        encadrant = data.get('encadrant', '')
        description = data.get('description')
        
        if not all([nom, entreprise, poste, duree, description]):
            return jsonify({'error': 'Tous les champs sont requis'}), 400
        
        print("Génération du code LaTeX avec Gemini...")
        latex_code = generer_code_latex(nom, entreprise, poste, duree, encadrant, description)
        
        print("Compilation du PDF avec pdflatex...")
        pdf_path = compiler_latex_vers_pdf(latex_code)
        
        return jsonify({
            'success': True,
            'latexCode': latex_code,
            'pdfUrl': '/download/pdf'
        })
    
    except Exception as e:
        print(f"Erreur: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/download/pdf')
def download_pdf():
    """
    Télécharger le PDF généré
    """
    pdf_path = OUTPUT_DIR / 'rapport_stage.pdf'
    
    if not pdf_path.exists():
        return jsonify({'error': 'PDF non trouvé'}), 404
    
    return send_file(
        pdf_path,
        mimetype='application/pdf',
        as_attachment=True,
        download_name='rapport_stage.pdf'
    )


if __name__ == '__main__':
    print("=" * 50)
    print("Serveur de génération de rapports de stage")
    print("=" * 50)
    print(f"API Key Gemini configurée: {'Oui' if GEMINI_API_KEY != 'VOTRE_CLE_API' else 'NON - À CONFIGURER!'}")
    print(f"Dossier de sortie: {OUTPUT_DIR.absolute()}")
    print("\nOuvrez votre navigateur à: http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
