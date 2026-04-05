// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    // Marquer le body comme chargé
    document.body.classList.add('loaded');
});

// Fonction de copie pour les contacts dans le footer
function copyText(text, element) {
    navigator.clipboard.writeText(text).then(() => {
        const copyEl = element.classList.contains('copy-text') ? element : element.querySelector('.copy-text');
        copyEl.classList.add('copied');
        setTimeout(() => copyEl.classList.remove('copied'), 2000);
    }).catch(err => {
        console.error('Erreur:', err);
        // Fallback pour anciens navigateurs
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        
        // Feedback même en cas d'erreur
        const copyEl = element.classList.contains('copy-text') ? element : element.querySelector('.copy-text');
        copyEl.classList.add('copied');
        setTimeout(() => copyEl.classList.remove('copied'), 2000);
    });
}