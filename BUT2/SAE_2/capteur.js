// Initialisation au chargement
document.addEventListener('DOMContentLoaded', function() {
    // Animation de fondu au chargement
    document.body.style.opacity = '1';
    
    // Lazy loading des images
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('.sae-image[loading="lazy"], .gallery-grid img[loading="lazy"]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                    observer.unobserve(img);
                }
            });
        });

        lazyImages.forEach(img => {
            if (img.dataset.src) {
                imageObserver.observe(img);
            }
        });
    }
});

// Fonction de copie améliorée
function copyText(text, element) {
    navigator.clipboard.writeText(text).then(() => {
        element.classList.add('copied');
        setTimeout(() => element.classList.remove('copied'), 2000);
    }).catch(err => {
        console.error('Erreur de copie:', err);
        // Fallback pour anciens navigateurs
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        element.classList.add('copied');
        setTimeout(() => element.classList.remove('copied'), 2000);
    });
}

// Animation pour les signaux cardiaques (optionnel)
function initHeartbeatAnimation() {
    const heartbeatElements = document.querySelectorAll('.heartbeat');
    heartbeatElements.forEach(el => {
        el.style.animation = 'heartbeat 1.5s infinite';
    });
}