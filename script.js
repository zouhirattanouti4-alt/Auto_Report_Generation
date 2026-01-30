document.addEventListener('DOMContentLoaded', function() {
    const generateBtn = document.getElementById('generateBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    const resultsSection = document.getElementById('resultsSection');
    const latexCodeElement = document.getElementById('latexCode');
    const pdfDownloadDiv = document.getElementById('pdfDownload');
    const copyBtn = document.getElementById('copyBtn');
    const errorMessage = document.getElementById('errorMessage');

    generateBtn.addEventListener('click', async function() {
        const nom = document.getElementById('nom').value.trim();
        const entreprise = document.getElementById('entreprise').value.trim();
        const poste = document.getElementById('poste').value.trim();
        const duree = document.getElementById('duree').value.trim();
        const encadrant = document.getElementById('encadrant').value.trim();
        const description = document.getElementById('description').value.trim();

        if (!nom || !entreprise || !poste || !duree || !description) {
            alert('Veuillez remplir tous les champs obligatoires');
            return;
        }

        generateBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline-block';
        errorMessage.style.display = 'none';

        try {
            const response = await fetch('/api/generate-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    nom,
                    entreprise,
                    poste,
                    duree,
                    encadrant,
                    description
                })
            });

            if (!response.ok) {
                throw new Error('Erreur lors de la génération du rapport');
            }

            const data = await response.json();

            latexCodeElement.textContent = data.latexCode;

            pdfDownloadDiv.innerHTML = `
                <a href="${data.pdfUrl}" class="download-link" download="rapport_stage.pdf">
                    📥 Télécharger le PDF
                </a>
            `;

            resultsSection.style.display = 'block';

            resultsSection.scrollIntoView({ behavior: 'smooth' });

        } catch (error) {
            console.error('Erreur:', error);
            errorMessage.textContent = `Erreur: ${error.message}. Veuillez vérifier votre configuration backend.`;
            errorMessage.style.display = 'block';
        } finally {
            generateBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';
        }
    });

    copyBtn.addEventListener('click', function() {
        const latexCode = latexCodeElement.textContent;
        
        navigator.clipboard.writeText(latexCode).then(function() {
            const originalText = copyBtn.textContent;
            copyBtn.textContent = '✅ Copié !';
            copyBtn.style.background = '#27ae60';
            
            setTimeout(function() {
                copyBtn.textContent = originalText;
                copyBtn.style.background = '#667eea';
            }, 2000);
        }).catch(function(err) {
            console.error('Erreur de copie:', err);
            alert('Impossible de copier le code');
        });
    });
});
