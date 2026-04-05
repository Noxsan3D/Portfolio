// Fonction de copie
function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Copié dans le presse-papiers : ' + text);
    }).catch(err => {
        console.error('Erreur de copie :', err);
        // Fallback pour anciens navigateurs
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        alert('Copié (méthode alternative) : ' + text);
    });
}

// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    // Animation de fondu au chargement
    document.body.style.opacity = '1';
    
    // Lazy loading des images
    const images = document.querySelectorAll('.sae-image');
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                    }
                    imageObserver.unobserve(img);
                }
            });
        });

        images.forEach(img => {
            if (img.dataset.src) {
                imageObserver.observe(img);
            }
        });
    }
});