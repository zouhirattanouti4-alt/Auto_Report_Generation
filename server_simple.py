"""
Serveur Flask pour le générateur de rapports de stage
Version simplifiée avec template LaTeX intégré
"""

import os
import subprocess
import tempfile
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from pathlib import Path

app = Flask(__name__, static_folder='.')
CORS(app)

OUTPUT_DIR = Path('./output')
OUTPUT_DIR.mkdir(exist_ok=True)

def generer_code_latex_template(nom, entreprise, poste, duree, encadrant, description):
    """
    Génère un code LaTeX professionnel avec un template
    """
    
    latex_code = r"""\documentclass[12pt,a4paper]{report}

% Packages essentiels
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[french]{babel}
\usepackage{geometry}
\usepackage{hyperref}
\usepackage{graphicx}
\usepackage{setspace}
\usepackage{fancyhdr}

% Configuration de la page
\geometry{margin=2.5cm}
\onehalfspacing

% En-têtes et pieds de page
\pagestyle{fancy}
\fancyhf{}
\rhead{\thepage}
\lhead{\leftmark}
\renewcommand{\headrulewidth}{0.5pt}

% Informations du document
\title{Rapport de Stage}
\author{""" + nom + r"""}
\date{\today}

\begin{document}

% Page de garde
\begin{titlepage}
    \centering
    \vspace*{2cm}
    
    {\Huge\bfseries Rapport de Stage\par}
    \vspace{1.5cm}
    
    {\Large """ + poste + r"""\par}
    \vspace{2cm}
    
    {\large\bfseries """ + nom + r"""\par}
    \vspace{1cm}
    
    {\large """ + entreprise + r"""\par}
    \vspace{1cm}
    
    {\large """ + duree + r"""\par}
    \vspace{2cm}
    
    """ + (r"{\normalsize Encadrant : " + encadrant + r"\par}" if encadrant else "") + r"""
    
    \vfill
    
    {\large \today\par}
\end{titlepage}

% Table des matières
\tableofcontents
\newpage

% Remerciements
\chapter*{Remerciements}
\addcontentsline{toc}{chapter}{Remerciements}

Je tiens à exprimer ma profonde gratitude à toutes les personnes qui ont contribué au succès de ce stage.

Je remercie particulièrement l'entreprise """ + entreprise + r""" de m'avoir accueilli et permis de réaliser ce stage enrichissant.

""" + (r"Mes remerciements vont également à " + encadrant + r", mon encadrant de stage, pour son accompagnement, ses conseils précieux et sa disponibilité tout au long de cette période." if encadrant else "") + r"""

\newpage

% Introduction
\chapter{Introduction}

Ce rapport présente mon expérience de stage effectué au sein de l'entreprise """ + entreprise + r""" en tant que """ + poste + r""".

Cette période de stage, qui s'est déroulée """ + duree + r""", m'a permis de découvrir le monde professionnel et d'acquérir de nouvelles compétences dans un environnement stimulant.

L'objectif de ce stage était de mettre en pratique les connaissances théoriques acquises lors de ma formation et de développer mes compétences professionnelles.

\newpage

% Présentation de l'entreprise
\chapter{Présentation de l'entreprise}

\section{Informations générales}

L'entreprise """ + entreprise + r""" est une organisation dynamique qui évolue dans un secteur en constante évolution.

\section{Activités principales}

L'entreprise se distingue par son expertise et son engagement envers l'excellence.

\section{Organisation}

La structure organisationnelle de l'entreprise favorise la collaboration et l'innovation.

\newpage

% Missions et activités
\chapter{Missions et activités réalisées}

\section{Contexte du stage}

""" + description + r"""

\section{Missions principales}

Durant ce stage, j'ai eu l'opportunité de travailler sur différents projets et missions qui m'ont permis de développer mes compétences.

\section{Activités quotidiennes}

Mes activités quotidiennes comprenaient diverses tâches qui ont contribué à ma formation professionnelle et à mon développement personnel.

\newpage

% Compétences acquises
\chapter{Compétences acquises}

\section{Compétences techniques}

Ce stage m'a permis d'acquérir et de développer de nombreuses compétences techniques essentielles pour mon développement professionnel.

\section{Compétences transversales}

Au-delà des compétences techniques, j'ai également développé des compétences transversales importantes telles que :

\begin{itemize}
    \item La communication professionnelle
    \item Le travail en équipe
    \item La gestion du temps
    \item L'adaptabilité
    \item L'autonomie
\end{itemize}

\section{Apports personnels}

Cette expérience m'a permis de mieux comprendre le monde professionnel et de confirmer mon orientation professionnelle.

\newpage

% Conclusion
\chapter{Conclusion}

Ce stage au sein de """ + entreprise + r""" a été une expérience extrêmement enrichissante et formatrice.

Il m'a permis de mettre en pratique mes connaissances théoriques dans un contexte professionnel réel et de développer de nouvelles compétences.

Les missions qui m'ont été confiées ont contribué à renforcer ma motivation et à consolider mon projet professionnel.

Je remercie encore une fois toute l'équipe pour son accueil chaleureux et son soutien durant cette période.

\end{document}
"""
    
    return latex_code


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
            for i in range(2):
                result = subprocess.run(
                    ['pdflatex', '-interaction=nonstopmode', '-halt-on-error', 'rapport.tex'],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode != 0 and i == 1:  
                    print("Erreur pdflatex:")
                    print(result.stdout)
                    print(result.stderr)
                    raise Exception(f"Erreur de compilation LaTeX")
            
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
        
        print("Génération du code LaTeX...")
        latex_code = generer_code_latex_template(nom, entreprise, poste, duree, encadrant, description)
        
        print("Compilation du PDF avec pdflatex...")
        pdf_path = compiler_latex_vers_pdf(latex_code)
        
        return jsonify({
            'success': True,
            'latexCode': latex_code,
            'pdfUrl': '/download/pdf'
        })
    
    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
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
    print("Version avec template LaTeX intégré")
    print("=" * 50)
    print(f"Dossier de sortie: {OUTPUT_DIR.absolute()}")
    print("\nOuvrez votre navigateur à: http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
